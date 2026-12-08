"""Conservative local branch migration preflight. No queue, binding or seal writes."""
import contextlib
import fcntl
import json
import re
import subprocess
from pathlib import Path
from . import queue_db
from .core import ROOT, STATE, Blocked, digest, edition_packets, read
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

def preflight(source_sha,target_sha,*,root=ROOT,state=STATE):
    """Verify exact locally available refs, committed assets and stopped state.

    A PASS only permits designing/applying an explicit binding migration later.
    It neither changes the binding nor authorizes starting production.
    """
    if not all(isinstance(x,str) and re.fullmatch(r"[0-9a-f]{40}",x) for x in (source_sha,target_sha)):
        raise ValueError("full lowercase source and target commit SHAs required")
    root,state=Path(root).resolve(),Path(state)
    with stopped_lock(state):
        binding=read(_safe(state/"git-branch.json",state))
        old=binding.get("branch") if isinstance(binding,dict) else None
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
        checked=0; problems=[]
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
                tracked=set(_git(root,"ls-tree","-r","--name-only","-z",target_sha,"--",*paths).decode().split("\0"))-{""}
                wanted={ep["dest"]+"/"+name for ep in editions for name in expected[ep["variant"]]}
                # Scaffold .gitkeep is not part of the sealed inventory.
                tracked={p for p in tracked if not p.endswith("/.gitkeep")}
                if tracked!=wanted:
                    raise Blocked("committed inventory differs from seal")
            except (Blocked,KeyError,ValueError,OSError,TypeError):
                problems.append({"topic_id":row["key"],"reason":"completed asset requires manual reconciliation"})
        return {"schema_version":1,"read_only":True,"old_branch":old,"source_sha":source_sha,"target_sha":target_sha,
                "checked_completed":checked,"queue_rows":len(rows),"problems":problems,"eligible_for_next_phase":not problems,
                "binding_changed":False,"production_authorized":False,
                "next":"explicit migration transaction with SQLite backup and binding receipt; not implemented by preflight"}
