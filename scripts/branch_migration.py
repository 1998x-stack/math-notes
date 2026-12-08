"""Conservative local branch migration with explicit plan authorization and replay."""
import contextlib
import fcntl
import hashlib
import json
import os
import re
import sqlite3
import subprocess
import uuid
from pathlib import Path
from . import queue_db
from .core import ROOT, STATE, Blocked, atomic_json, digest, edition_packets, read, sha
from .sync import _seal_matches
from .triage import ACTIVE

def _git(root,*args):
    try:
        p=subprocess.run(["git","--no-optional-locks","-C",str(root),*args],capture_output=True,timeout=120)
    except (OSError,subprocess.TimeoutExpired) as e:
        raise Blocked("migration Git inspection unavailable") from e
    if p.returncode:
        raise Blocked("migration Git check failed: "+args[0])
    return p.stdout

def _safe(path,state):
    for p in (path,*path.parents):
        if p.is_symlink():
            raise Blocked("symlink in migration state")
        if p==state:
            break
    return path

@contextlib.contextmanager
def stopped_lock(state):
    # Existing lock only: dry-run never creates state or a lock file.
    p=_safe(state/"controller.lock",state)
    if not p.is_file():
        raise Blocked("existing controller lock required; no migration state created")
    with p.open("rb") as f:
        try:
            fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB)
        except BlockingIOError as e:
            raise Blocked("controller is running; stop before migration") from e
        yield

def _validate_shas(source_sha,target_sha):
    if not all(isinstance(x,str) and re.fullmatch(r"[0-9a-f]{40}",x) for x in (source_sha,target_sha)):
        raise ValueError("full lowercase source and target commit SHAs required")

def _plan_locked(source_sha,target_sha,root,state,original_binding,*,inventory_sha=None):
    """Caller holds controller lock. No writes."""
    old=original_binding.get("branch") if isinstance(original_binding,dict) else None
    if not isinstance(old,str) or not old.startswith("refs/heads/") or old=="refs/heads/main":
        raise Blocked("expected original non-main queue binding")
    _git(root,"check-ref-format",old)
    current=_git(root,"symbolic-ref","--quiet","HEAD").decode().strip()
    if current!="refs/heads/main":
        raise Blocked("preflight requires main checked out after stopping original controller")
    if _git(root,"rev-parse","--verify",old+"^{commit}").decode().strip()!=source_sha:
        raise Blocked("original local branch tip differs from supplied source SHA")
    if _git(root,"rev-parse","--verify","HEAD^{commit}").decode().strip()!=target_sha:
        raise Blocked("main HEAD differs from supplied target SHA")
    _git(root,"merge-base","--is-ancestor",source_sha,target_sha)
    if _git(root,"status","--porcelain=v1","--untracked-files=all"):
        raise Blocked("working tree/index must be clean before migration")
    for name in ("git-pending.json",):
        if _safe(state/name,state).exists():
            raise Blocked("pending Git transaction; resolve on original branch")
    for name in ("git-receipts","recovery-journal","asset-transactions"):
        folder=_safe(state/name,state)
        if folder.exists() and any(folder.iterdir()):
            raise Blocked("pending "+name+"; resolve on original branch")
    with contextlib.closing(queue_db.connect_readonly(_safe(state/"jobs.sqlite3",state))) as conn:
        rows=[dict(r) for r in conn.execute("SELECT * FROM jobs ORDER BY key")]
    active=[r["key"] for r in rows if r["status"] in ACTIVE]
    if active:
        raise Blocked("active/interrupted queue rows remain; recover on original branch before migration")
    checked=0; problems=[]; sealed=[]
    object_format=_git(root,"rev-parse","--show-object-format").decode().strip()
    if object_format not in {"sha1","sha256"}: raise Blocked("unsupported Git object format")
    for row in rows:
        if row["status"] not in queue_db.DONE:
            continue
        checked+=1
        try:
            key,fp=row["key"],row["fingerprint"]
            if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9-]*",key) or not re.fullmatch(r"[0-9a-f]{64}",fp):
                raise Blocked("invalid row identity")
            packet=json.loads(row["packet"])
            if packet["key"]!=key or packet["fingerprint"]!=fp or digest({k:v for k,v in packet.items() if k!="fingerprint"})!=fp:
                raise Blocked("row packet mismatch")
            seal=_safe(state/"work"/key/fp/"seal.json",state)
            if not seal.is_file() or not _seal_matches(packet,seal)[0]:
                raise Blocked("completed seal unavailable or differs")
            expected=read(seal)
            editions=edition_packets(packet)
            paths=[ep["dest"] for ep in editions]
            tracked={}
            for item in _git(root,"ls-tree","-r","-z",inventory_sha or target_sha,"--",*paths).split(b"\0"):
                if not item: continue
                info,name=item.split(b"\t",1)
                mode,kind,oid=info.decode("ascii").split()
                rel=name.decode("utf-8")
                if rel.endswith("/.gitkeep"): continue
                if kind!="blob" or mode not in {"100644","100755"}: raise Blocked("non-regular committed asset")
                tracked[rel]=oid
            wanted={ep["dest"]+"/"+name: h for ep in editions for name,h in expected[ep["variant"]].items()}
            if set(tracked)!=set(wanted):
                raise Blocked("committed inventory differs from seal")
            for rel,h in wanted.items():
                p=_safe(root/rel,root)
                if not p.is_relative_to(root/"notes"): raise Blocked("asset outside notes")
                raw=p.read_bytes()
                if hashlib.sha256(raw).hexdigest()!=h or hashlib.new(object_format,b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()!=tracked[rel]:
                    raise Blocked("committed asset bytes differ from seal")
            sealed.append({"topic_id":key,"fingerprint":fp,"seal_hash":digest(expected)})
        except (Blocked,KeyError,ValueError,OSError,TypeError):
            problems.append({"topic_id":row["key"],"reason":"completed asset requires manual reconciliation"})
    plan={"schema_version":2,"old_branch":old,"source_sha":source_sha,"target_sha":target_sha,
          "queue_hash":digest(rows),"completed_seals_hash":digest(sealed),
          "checked_completed":checked,"queue_rows":len(rows),"problems":problems}
    return {**plan,"plan_sha":digest(plan),"eligible_for_next_phase":not problems}

def _marker(state):
    return _safe(state/"branch-migration-pending.json",state)

def preflight(source_sha,target_sha,*,root=ROOT,state=STATE):
    _validate_shas(source_sha,target_sha)
    root,state=Path(root).resolve(),Path(state).absolute()
    with stopped_lock(state):
        if _marker(state).exists():
            raise Blocked("pending branch migration; replay explicit apply")
        binding=read(_safe(state/"git-branch.json",state))
        plan=_plan_locked(source_sha,target_sha,root,state,binding)
        return {**plan,"read_only":True,"binding_changed":False,"production_authorized":False,
                "next":"review plan_sha; explicit migration-apply with exact same SHAs and plan hash"}

def _fsync_dir(path):
    fd=os.open(path,os.O_RDONLY)
    try:os.fsync(fd)
    finally:os.close(fd)

def _backup(state,plan):
    parent=_safe(state/"archive"/"branch-migration",state)
    parent.mkdir(parents=True,exist_ok=True)
    folder=parent/(plan["plan_sha"]+"-"+uuid.uuid4().hex)
    folder.mkdir(mode=0o700)
    path=folder/"jobs.sqlite3"
    with contextlib.closing(queue_db.connect_readonly(_safe(state/"jobs.sqlite3",state))) as source:
        with contextlib.closing(sqlite3.connect(path)) as target:
            source.backup(target)
            target.row_factory=sqlite3.Row
            rows=[dict(r) for r in target.execute("SELECT * FROM jobs ORDER BY key")]
            if digest(rows)!=plan["queue_hash"] or target.execute("PRAGMA quick_check").fetchone()[0]!="ok":
                raise Blocked("backup differs from reviewed queue")
    os.chmod(path,0o600)
    with path.open("rb") as f:os.fsync(f.fileno())
    _fsync_dir(folder);_fsync_dir(parent)
    return folder,sha(path)

def apply(source_sha,target_sha,plan_sha,*,root=ROOT,state=STATE):
    """Only binding is mutated; queue, seals and work are unchanged.
    Pending intent survives interruption and blocks ordinary production.
    """
    _validate_shas(source_sha,target_sha)
    if not re.fullmatch(r"[0-9a-f]{64}",plan_sha): raise ValueError("full plan hash required")
    root,state=Path(root).resolve(),Path(state).absolute()
    with stopped_lock(state):
        marker=_marker(state)
        binding_path=_safe(state/"git-branch.json",state)
        binding=read(binding_path)
        new_binding={"branch":"refs/heads/main"}
        if marker.exists():
            tx=read(marker)
            if tx.get("kind")=="rollback":raise Blocked("pending rollback; replay migration-rollback")
            if tx.get("plan",{}).get("plan_sha")!=plan_sha or tx["plan"].get("source_sha")!=source_sha or tx["plan"].get("target_sha")!=target_sha:
                raise Blocked("pending migration differs from supplied plan")
            original=tx["before"]
            if tx["after"]!=new_binding or binding not in (original,new_binding):
                raise Blocked("migration binding changed unexpectedly")
            folder=_safe(state/tx["backup_dir"],state)
            if folder.parent!=state/"archive"/"branch-migration" or not folder.name.startswith(plan_sha+"-"):
                raise Blocked("invalid migration backup path")
            backup=_safe(folder/"jobs.sqlite3",state)
            if not backup.is_file() or sha(backup)!=tx["backup_sha"]:
                raise Blocked("migration backup missing or changed")
        else:
            original=binding
            plan=_plan_locked(source_sha,target_sha,root,state,original)
            if not plan["eligible_for_next_phase"] or plan["plan_sha"]!=plan_sha:
                raise Blocked("migration plan is stale or contains conflicts")
            folder,backup_sha=_backup(state,plan)
            tx={"schema_version":1,"plan":plan,"before":original,"after":new_binding,
                "backup_dir":folder.relative_to(state).as_posix(),"backup_sha":backup_sha}
            atomic_json(marker,tx)
        reviewed=_plan_locked(source_sha,target_sha,root,state,original)
        if reviewed!=tx["plan"] or not reviewed["eligible_for_next_phase"]:
            raise Blocked("migration evidence changed since intent; preserve pending transaction")
        if binding!=new_binding:atomic_json(binding_path,new_binding)
        receipt=_safe(folder/"receipt.json",state)
        if receipt.exists():
            if read(receipt)!=tx:raise Blocked("migration receipt collision")
        else:atomic_json(receipt,tx)
        marker.unlink();_fsync_dir(state)
        return {"ok":True,"binding_changed":True,"plan_sha":plan_sha,"receipt":str(receipt),
                "queue_mutated":False,"production_authorized":False,
                "next":"run read-only triage and verify before starting production"}


def rollback(plan_sha,receipt_sha,*,root=ROOT,state=STATE):
    """Undo only a completed binding migration whose evidence has not changed.

    Keep main checked out until this transaction finishes. No checkout, database
    restore, seal rewrite, work removal or Git mutation is performed. If either
    commit, the queue, completed assets or the receipt differs, stop. In
    particular, a source branch with older completed notes must be reconciled
    separately, not blindly restored.
    """
    if not all(isinstance(x,str) and re.fullmatch(r"[0-9a-f]{64}",x) for x in (plan_sha,receipt_sha)):
        raise ValueError("full plan and original receipt SHA-256 required")
    root,state=Path(root).resolve(),Path(state).absolute()
    with stopped_lock(state):
        marker=_marker(state)
        parent=_safe(state/"archive"/"branch-migration",state)
        matches=[]
        for folder in sorted(parent.glob(plan_sha+"-*")):
            path=_safe(folder/"receipt.json",state)
            if path.is_file() and sha(path)==receipt_sha:matches.append(path)
        if len(matches)!=1:raise Blocked("expected exactly one matching completed migration receipt")
        receipt=matches[0];tx=read(receipt);plan=tx["plan"]
        if plan.get("plan_sha")!=plan_sha or digest({k:v for k,v in plan.items() if k not in {"plan_sha","eligible_for_next_phase"}})!=plan_sha or not plan.get("eligible_for_next_phase"):
            raise Blocked("migration receipt plan invalid")
        if tx["after"]!={"branch":"refs/heads/main"} or tx["before"]!={"branch":plan["old_branch"]} or tx["backup_dir"]!=receipt.parent.relative_to(state).as_posix():
            raise Blocked("migration receipt identity invalid")
        backup=_safe(receipt.parent/"jobs.sqlite3",state)
        if not backup.is_file() or sha(backup)!=tx["backup_sha"]:raise Blocked("migration backup missing or changed")
        _validate_shas(plan["source_sha"],plan["target_sha"])
        binding_path=_safe(state/"git-branch.json",state)
        binding=read(binding_path)
        done=_safe(receipt.parent/"rollback-receipt.json",state)
        intent={"kind":"rollback","plan_sha":plan_sha,"receipt_sha":receipt_sha,
                "before":tx["after"],"after":tx["before"]}
        if marker.exists():
            if read(marker)!=intent:raise Blocked("another migration transaction is pending")
            if binding not in (intent["before"],intent["after"]):raise Blocked("rollback binding changed")
        elif binding!=intent["before"]:
            if done.is_file() and read(done)==intent and binding==intent["after"]:
                return {"ok":True,"already_rolled_back":True,"binding":binding,"queue_mutated":False,"production_authorized":False}
            raise Blocked("current binding differs from migration target")
        elif done.exists():
            raise Blocked("rollback receipt already exists; inspect history")
        # Require exact original evidence on both target and source trees. This
        # rejects old production branches lacking newer sealed topic revisions.
        for inventory in (plan["target_sha"],plan["source_sha"]):
            reviewed=_plan_locked(plan["source_sha"],plan["target_sha"],root,state,tx["before"],inventory_sha=inventory)
            if reviewed!=plan or not reviewed["eligible_for_next_phase"]:
                raise Blocked("rollback evidence changed or source asset mismatch")
        if not marker.exists():atomic_json(marker,intent)
        if binding!=intent["after"]:atomic_json(binding_path,intent["after"])
        if done.exists():
            if read(done)!=intent:raise Blocked("rollback receipt collision")
        else:atomic_json(done,intent)
        marker.unlink();_fsync_dir(state)
        return {"ok":True,"binding":intent["after"],"receipt":str(done),
                "queue_mutated":False,"production_authorized":False,
                "next":"switch to the original exact local branch only after inspecting receipt; do not start production automatically"}
