"""Explicit asset adoption and versioned revision.

All callers hold controller_lock. No publication status is upgraded. Adoption
requires exact reproducibility and fresh independent math review. A revision is
staged separately, then explicitly installed and sealed only after a scoped Git
commit. Archived original files are never removed.
"""
import os, re, shutil, time, uuid
from pathlib import Path
from .core import (ROOT,STATE,SKILL,Blocked,read,atomic_json,digest,canonical,sha,
                   inventory,guard_dest,edition_packets,assert_current)
from .bundle import derive,validate_bundle
from .workflow import (math_review,bounded_content,communication_preflight,render,
                       check_assets,check_platform_bodies,review_visual,comparison_sheet)
from .verify_assets import verify_rendered_edition
from .review_coverage import report as coverage_report
from .recovery_ops import inspect_existing
from .sync import _seal_matches

DONE={"VERIFIED","MANUAL_REVIEW","VISUAL_SKIPPED","REUSED"}

def _safe(path):
    for p in (path,*path.parents):
        if p.is_symlink(): raise Blocked("symlink in lifecycle path")
        if p==ROOT: break
    return path

def _folder(key,revision):
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9-]*",key) or not re.fullmatch(r"[0-9a-f]{32}",revision):
        raise Blocked("invalid revision identity")
    return _safe(STATE/"revisions"/key/revision)

def _marker(key):
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9-]*",key): raise Blocked("invalid topic")
    return _safe(STATE/"asset-transactions"/(key+".json"))

def assert_idle():
    folder=_safe(STATE/"asset-transactions")
    if any(folder.glob("*.json")):
        raise Blocked("pending asset revision; finish apply-revision/reseal before production or queue maintenance")

def _row(conn,key):
    r=conn.execute("SELECT * FROM jobs WHERE key=?",(key,)).fetchone()
    return dict(r) if r else None

def _inventory(packet,paths):
    return {ep["variant"]:inventory(paths[ep["variant"]],ignore_gitkeep=True) for ep in edition_packets(packet)}

def _paths(packet):
    return {ep["variant"]:guard_dest(ep) for ep in edition_packets(packet)}

def _head(journal,packet,inv):
    files={}
    for ep in edition_packets(packet):
        for name,h in inv[ep["variant"]].items():
            files[ep["dest"]+"/"+name]=h
    if not journal.head_matches(files):
        raise Blocked("asset bytes do not match committed Git HEAD")
    for ep in edition_packets(packet):
        prefix=ep["dest"]+"/"
        tracked=set(journal.git("ls-tree","-r","-z","--name-only","HEAD","--",ep["dest"]).decode().split("\0"))-{""}
        expected={prefix+n for n in inv[ep["variant"]]}
        if tracked-{prefix+".gitkeep"}!=expected: raise Blocked("Git HEAD has extra or missing edition files")
    return journal.git("rev-parse","HEAD").decode().strip()

def _fsync_dir(path):
    fd=os.open(path,os.O_RDONLY)
    try: os.fsync(fd)
    finally: os.close(fd)

def _copy(source,target,expected):
    if target.exists():
        if inventory(target,ignore_gitkeep=True)!=expected: raise Blocked("existing lifecycle copy differs")
        return
    target.parent.mkdir(parents=True,exist_ok=True)
    tmp=target.parent/(".copy-"+uuid.uuid4().hex)
    shutil.copytree(source,tmp)
    if inventory(tmp,ignore_gitkeep=True)!=expected: raise Blocked("lifecycle snapshot differs")
    os.rename(tmp,target)
    _fsync_dir(target.parent)

def _bundle(packet,paths):
    b={ep["routing"]["language"]:read(paths[ep["variant"]]/"content.json")
       for ep in edition_packets(packet) if ep["routing"]["platform"]=="xiaohongshu"}
    validate_bundle(b,packet)
    return b

def _review(pi,packet,bundle,work,c):
    feedback=communication_preflight(bundle,work,c)
    if feedback is not None: raise Blocked("communication preflight failed: "+str(feedback)[:600])
    atomic_json(work/"coverage.json",coverage_report(packet["topic"],bundle))
    math=bounded_content(lambda:math_review(pi,packet,bundle,work))
    atomic_json(work/"math-review.json",math)
    if math["verdict"]!="pass": raise Blocked("independent bilingual math/scope review did not pass")
    return math

def _visual(pi,packet,decks,page_map,work,c):
    if c["visual"]!="agent":
        return {v:{"verdict":"pending","evidence":["NOT_RUN: visual review not configured"]} for v in decks}
    ordered=[next(ep["variant"] for ep in edition_packets(packet)
                  if ep["routing"]["language"]==l and ep["routing"]["platform"]==p)
             for l in ("zh-CN","en") for p in ("xiaohongshu","douyin","wechat")]
    sheets=[comparison_sheet(page_map,ordered,i,work) for i in range(1,len(decks[ordered[0]]["cards"])+1)]
    results={}
    for v in ordered:
        results[v]=bounded_content(lambda:review_visual(pi,packet,decks[v],page_map[v],work,v,sheets if v==ordered[0] else None))
        if results[v]["verdict"]!="pass": raise Blocked("visual review did not pass: "+v)
    return results

def _receipt(folder,packet,row,kind,base,new,head,math,visual):
    tx={"revision":folder.name,"kind":kind,"packet":packet,"row":row,"base":base,"new":new,
        "base_commit":head,"math_review_sha256":sha(folder/"math-review.json"),
        "visual_review_sha256":sha(folder/"visual-reviews.json"),"created_at":time.time()}
    atomic_json(folder/"receipt.json",tx)
    return tx

def prepare(conn,packet,c,pi,journal,candidate=None):
    """Prepare an adoption (no candidate) or a revision (full bilingual JSON)."""
    assert_idle(); assert_current(packet)
    key=packet["key"]; row=_row(conn,key)
    if not row: raise Blocked("inspect/enqueue the topic before lifecycle operations")
    kind="adoption" if candidate is None else "revision"
    if kind=="adoption" and row["status"]!="BLOCKED": raise Blocked("adoption requires BLOCKED existing assets")
    if kind=="revision" and row["status"] not in DONE: raise Blocked("revision requires a completed topic")
    paths=_paths(packet); base=_inventory(packet,paths); head=_head(journal,packet,base)
    old=__import__("json").loads(row["packet"])
    if kind=="revision":
        seal=_safe(STATE/"work"/key/row["fingerprint"]/"seal.json")
        if not seal.is_file() or not _seal_matches(old,seal)[0]:
            raise Blocked("original active seal must match before revising")
    folder=_folder(key,uuid.uuid4().hex); folder.mkdir(parents=True,exist_ok=False)
    for v,path in paths.items(): _copy(path,folder/"previous"/v,base[v])
    if kind=="adoption":
        check=inspect_existing(packet,c)
        if not check["ok"]: raise Blocked("existing six-edition asset inspection failed")
        bundle=_bundle(packet,paths)
    else:
        bundle=read(candidate); validate_bundle(bundle,packet)
    math=_review(pi,packet,bundle,folder,c)
    decks=derive(bundle,packet); page_map={}
    for ep in edition_packets(packet):
        v=ep["variant"]; out=folder/"ready"/v
        if kind=="adoption":
            result=verify_rendered_edition(paths[v],ep,folder/"rebuild"/v,c)
            atomic_json(folder/"verification"/(v+".json"),result)
            _copy(paths[v],out,base[v]); page_map[v]=check_assets(out)
        else:
            page_map[v]=render(decks[v],ep,out,c)
    check_platform_bodies(packet,folder/"ready",decks)
    visuals=_visual(pi,packet,decks,page_map,folder,c)
    atomic_json(folder/"visual-reviews.json",visuals)
    if kind=="revision":
        version=re.search(r"version:\s*['\"]?([0-9.]+)",(SKILL/"SKILL.md").read_text(encoding="utf-8"))
        if not version: raise Blocked("Skill version missing")
        import jsonschema
        schema=jsonschema.Draft202012Validator(read(ROOT/"schemas/publication.schema.json"))
        for ep in edition_packets(packet):
            v=ep["variant"]; out=folder/"ready"/v; q=ep["routing"]
            (out/"review.md").write_text("# Versioned revision (human approval NOT_RUN)\n\n"
                +"Source: "+str(packet["topic"].get("source",{}).get("url",""))+"\n"
                +"Revision: "+folder.name+"\n\nIndependent math review:\n"
                +__import__("json").dumps(math,ensure_ascii=False,indent=2)+"\n\nVisual review:\n"
                +__import__("json").dumps(visuals[v],ensure_ascii=False,indent=2)
                +"\n\nPublication remains reviewing. Platform testing NOT_RUN.\n",encoding="utf-8")
            pub={"schema_version":1,"topic_id":key,"variant":v,"title":decks[v]["title"],
                 "platform":q["platform"],"language":q["language"],"status":"reviewing",
                 "skill_version":version.group(1),"review":{"math":"pending","visual":"pending","evidence":"review.md"}}
            schema.validate(pub); atomic_json(out/"publication.json",pub)
    new=_inventory(packet,{v:folder/"ready"/v for v in decks})
    if _inventory(packet,paths)!=base: raise Blocked("live assets changed while staging")
    tx=_receipt(folder,packet,row,kind,base,new,head,math,visuals)
    if kind=="adoption":
        return reseal(conn,packet,folder.name,journal)
    return {"ok":True,"revision":folder.name,"status":"STAGED","folder":str(folder),
            "old_assets_preserved":True,"publication_unchanged":True,
            "next":"apply-revision, scoped Git commit, reseal"}

def _load(packet,revision):
    folder=_folder(packet["key"],revision); tx=read(folder/"receipt.json")
    if tx["packet"]!=packet or tx["revision"]!=revision:
        raise Blocked("revision packet changed; inspect and restage")
    for name,field in (("math-review.json","math_review_sha256"),("visual-reviews.json","visual_review_sha256")):
        if sha(folder/name)!=tx[field]: raise Blocked("revision review evidence changed")
    if read(folder/"math-review.json")["verdict"]!="pass": raise Blocked("revision math review missing PASS")
    for v in tx["new"]:
        if inventory(folder/"ready"/v,ignore_gitkeep=True)!=tx["new"][v] or inventory(folder/"previous"/v,ignore_gitkeep=True)!=tx["base"][v]:
            raise Blocked("revision staged or archived assets changed")
    return folder,tx

def _dest(ep):
    # guard_dest normally requires an existing directory. During replay the old
    # directory may have been moved; canonical planned paths and parent checks
    # still apply. No symlink or arbitrary destination is accepted.
    from catalog import note_dir,language_slot,variant_id
    q=ep["routing"]
    dest=note_dir(ep["topic"])/language_slot(q["language"])/q["platform"]
    if dest.relative_to(ROOT).as_posix()!=ep["dest"] or variant_id(q["platform"],q["language"])!=ep["variant"]:
        raise Blocked("revision destination mismatch")
    if not dest.is_relative_to(ROOT/"notes") or not dest.parent.is_dir(): raise Blocked("invalid revision parent")
    return _safe(dest)

def apply_revision(conn,packet,revision,journal):
    """Explicit replace, retaining old edition directories. Replay resumes each rename."""
    assert_current(packet); folder,tx=_load(packet,revision)
    if tx["kind"]!="revision" or _row(conn,packet["key"])!=tx["row"]:
        raise Blocked("revision base queue changed")
    marker=_marker(packet["key"]); intent={"revision":revision,"receipt":sha(folder/"receipt.json")}
    if marker.exists():
        if read(marker)!=intent: raise Blocked("another revision is pending")
    else:
        assert_idle()
        paths=_paths(packet)
        if _inventory(packet,paths)!=tx["base"]: raise Blocked("live assets differ from revision base")
        _head(journal,packet,tx["base"])
        # Complete install copies before intent. Old directories are never deleted.
        for v in tx["new"]: _copy(folder/"ready"/v,folder/"install"/v,tx["new"][v])
        atomic_json(marker,intent)
    for ep in edition_packets(packet):
        v=ep["variant"]; dest=_dest(ep); displaced=_safe(folder/"displaced"/v); staged=_safe(folder/"install"/v)
        if dest.exists() and inventory(dest,ignore_gitkeep=True)==tx["new"][v]:
            # Identical editions need not be moved.
            continue
        if dest.exists():
            if displaced.exists() or inventory(dest,ignore_gitkeep=True)!=tx["base"][v]:
                raise Blocked("unexpected live edition during revision")
            displaced.parent.mkdir(parents=True,exist_ok=True)
            os.rename(dest,displaced)
            _fsync_dir(dest.parent); _fsync_dir(displaced.parent)
        if not displaced.is_dir() or inventory(displaced,ignore_gitkeep=True)!=tx["base"][v]:
            raise Blocked("missing original edition during replay")
        if inventory(staged,ignore_gitkeep=True)!=tx["new"][v]: raise Blocked("install copy differs")
        if (displaced/".gitkeep").is_file() and not (staged/".gitkeep").exists():
            shutil.copy2(displaced/".gitkeep",staged/".gitkeep")
        os.rename(staged,dest)
        _fsync_dir(staged.parent); _fsync_dir(dest.parent)
    if _inventory(packet,_paths(packet))!=tx["new"]: raise Blocked("revision install incomplete")
    return {"ok":True,"revision":revision,"status":"INSTALLED_NOT_SEALED",
            "next":"commit only this topic directory, then reseal; do not run production yet"}

def reseal(conn,packet,revision,journal):
    """Seal only exact staged bytes committed to Git. Preserve prior seals."""
    assert_current(packet); folder,tx=_load(packet,revision); key=packet["key"]
    marker=_marker(key)
    if tx["kind"]=="revision":
        if not marker.exists():
            row=_row(conn,key)
            old=__import__("json").loads(row["packet"]) if row else {}
            if old.get("asset_revision")!=revision or row["status"]!="MANUAL_REVIEW":
                raise Blocked("revision not explicitly installed")
        elif read(marker)!={"revision":revision,"receipt":sha(folder/"receipt.json")}:
            raise Blocked("another revision is pending")
    elif marker.exists(): raise Blocked("pending revision prevents adoption")
    actual=_inventory(packet,_paths(packet))
    if actual!=tx["new"]: raise Blocked("live bytes do not match staged revision")
    head=_head(journal,packet,actual)
    for ep in edition_packets(packet):
        v=ep["variant"]
        for name in tx["base"][v].keys()-tx["new"][v].keys():
            if journal.git("show","HEAD:"+ep["dest"]+"/"+name,check=False).returncode==0:
                raise Blocked("obsolete revision file remains committed")
    # Distinct immutable packet identity prevents replacing an original seal.
    new_packet={**packet,"asset_revision":revision}; new_packet.pop("fingerprint")
    new_packet["fingerprint"]=digest(new_packet); fp=new_packet["fingerprint"]
    work=_safe(STATE/"work"/key/fp); seal=work/"seal.json"
    for v in actual: _copy(folder/"ready"/v,work/"ready"/v,actual[v])
    if seal.exists():
        if read(seal)!=actual: raise Blocked("revision seal collision")
    else: atomic_json(seal,actual)
    record={"revision":revision,"kind":tx["kind"],"receipt_sha256":sha(folder/"receipt.json"),
            "git_commit":head,"source_hash":packet["source_hash"],"seal":actual,
            "math_review_sha256":tx["math_review_sha256"],"visual_review_sha256":tx["visual_review_sha256"]}
    evidence=work/"lifecycle.json"
    if evidence.exists():
        # A replay can occur after an unrelated commit advances HEAD. The
        # original receipt pins the verified asset commit, not the latest HEAD.
        saved=read(evidence)
        pinned=saved.get("git_commit")
        if not isinstance(pinned,str) or not re.fullmatch(r"[0-9a-f]{40}",pinned):
            raise Blocked("invalid lifecycle commit identity")
        if journal.git("merge-base","--is-ancestor",pinned,head,check=False).returncode!=0:
            raise Blocked("lifecycle commit is not an ancestor of current HEAD")
        record["git_commit"]=pinned
        if saved!=record: raise Blocked("lifecycle receipt collision")
        # The first verified commit must also contain the exact asset tree.
        for ep in edition_packets(packet):
            v=ep["variant"]
            prefix=ep["dest"]+"/"
            tracked=set(journal.git("ls-tree","-r","-z","--name-only",pinned,"--",ep["dest"]).decode().split("\\0"))-{""}
            if tracked-{prefix+".gitkeep"}!={prefix+n for n in actual[v]}:
                raise Blocked("pinned lifecycle tree differs")
            from hashlib import sha256
            for name,expected in actual[v].items():
                if sha256(journal.git("show",pinned+":"+prefix+name)).hexdigest()!=expected:
                    raise Blocked("pinned lifecycle asset differs")
        head=pinned
    else: atomic_json(evidence,record)
    row=_row(conn,key)
    if row!=tx["row"]:
        if not row or row["fingerprint"]!=fp or row["status"]!="MANUAL_REVIEW":
            raise Blocked("queue changed since revision preparation")
    else:
        with conn:
            conn.execute("UPDATE jobs SET packet=?,fingerprint=?,status='MANUAL_REVIEW',attempts=0,error=NULL,updated=? WHERE key=?",
                         (canonical(new_packet),fp,time.time(),key))
    if marker.exists():
        marker.unlink(); _fsync_dir(marker.parent)
    return {"ok":True,"revision":revision,"status":"MANUAL_REVIEW","fingerprint":fp,
            "seal":"MATCH","git_commit":head,"publication_unchanged":tx["kind"]=="adoption",
            "human_approval":"NOT_RUN","platform_testing":"NOT_RUN"}
