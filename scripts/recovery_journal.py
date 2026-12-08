"""Durable checkpoint/queue transition; replay under controller_lock.

A journal is written before replacing a checkpoint. SQLite and files are not
one atomic transaction: replay accepts only the recorded before/after values.
Never remove receipts or recover by guessing.
"""
from pathlib import Path
import os, re, stat, time, uuid
from .core import Blocked, atomic_json, canonical, digest, read, sha, edition_packets, guard_dest

def _path(state,key):
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9-]*",key):
        raise Blocked("invalid recovery key")
    path=Path(state)/"recovery-journal"/(key+".json")
    for p in (Path(state),path.parent,path):
        if p.is_symlink(): raise Blocked("symlink in recovery journal")
    return path

def _checkpoint(state,key,fp):
    if not re.fullmatch(r"[0-9a-f]{64}",fp):
        raise Blocked("invalid recovery fingerprint")
    p=Path(state)/"work"/key/fp/"checkpoint.json"
    for q in (Path(state),Path(state)/"work",p.parent.parent,p.parent,p):
        if q.is_symlink(): raise Blocked("symlink in checkpoint path")
    return p

def pending(state,key):
    path=_path(state,key)
    return read(path) if path.exists() else None

def _row(conn,key):
    row=conn.execute("SELECT * FROM jobs WHERE key=?",(key,)).fetchone()
    return dict(row) if row else None

def _after(row,tx):
    return (row is not None and row["fingerprint"]==tx["packet"]["fingerprint"]
            and row["status"]==tx["status"] and row["attempts"]==tx.get("attempts",0)
            and row["key"]==tx["key"] and row["position"]==tx["row"]["position"]
            and row["error"]==tx["error"] and row["packet"]==canonical(tx["packet"]))

def apply(conn,state,tx):
    if tx.get("kind")=="restart": return _apply_restart(conn,Path(state),tx)
    if tx.get("kind") is not None: raise Blocked("unknown recovery transaction kind")
    key=tx["key"]; path=_path(state,key)
    if pending(state,key)!=tx: raise Blocked("recovery journal changed")
    current=_row(conn,key)
    before=tx["row"]
    if current!=before and not _after(current,tx):
        raise Blocked("queue changed since recovery intent")
    cp=_checkpoint(state,key,tx["packet"]["fingerprint"])
    old=read(cp) if cp.exists() else None
    if old not in (tx["target_before"],tx["checkpoint"]):
        raise Blocked("checkpoint changed since recovery intent")
    if _after(current,tx) and old!=tx["checkpoint"]:
        raise Blocked("committed queue has unexpected checkpoint")
    if old!=tx["checkpoint"]: atomic_json(cp,tx["checkpoint"])
    if current==before:
        with conn:
            conn.execute("UPDATE jobs SET packet=?,fingerprint=?,status=?,attempts=?,error=?,updated=? WHERE key=?",
                         (canonical(tx["packet"]),tx["packet"]["fingerprint"],tx["status"],tx.get("attempts",0),tx["error"],time.time(),key))
    # Immutable completed receipt. An interrupted receipt write can be replayed.
    receipt=_safe(Path(state)/"archive"/"recovery"/("transaction-"+digest(tx)+".json"),Path(state))
    if receipt.exists():
        if read(receipt)!=tx: raise Blocked("recovery receipt collision")
    else: atomic_json(receipt,tx)
    path.unlink()
    fd=os.open(path.parent,os.O_RDONLY)
    try: os.fsync(fd)
    finally: os.close(fd)
    return {"ok":True,"topic_id":key,"status":tx["status"],"fingerprint":tx["packet"]["fingerprint"],
            "archive":tx["archive"],"old_round":tx["old_round"],"new_round":tx["checkpoint"]["round"],
            "candidate_supplied":tx["checkpoint"].get("candidate") is not None,
            "review":"NOT_RUN: normal workflow must validate, review and render"}

def begin(conn,state,row,packet,checkpoint,target_before,archive,old_round,status="PENDING",error=None,attempts=0):
    key=row["key"]
    if pending(state,key) is not None: raise Blocked("pending recovery transaction; replay first")
    tx={"key":key,"row":row,"packet":packet,"checkpoint":checkpoint,"target_before":target_before,
        "archive":str(archive),"old_round":old_round,"status":status,"error":error,"attempts":attempts}
    atomic_json(_path(state,key),tx)
    return apply(conn,state,tx)

def replay_all(conn,state):
    folder=Path(state)/"recovery-journal"
    if folder.is_symlink(): raise Blocked("symlink in recovery journal directory")
    return [apply(conn,state,read(p)) for p in sorted(folder.glob("*.json"))]


def _safe(path,state):
    for p in (path,*path.parents):
        if p.is_symlink(): raise Blocked("symlink in restart transaction")
        if p==state: break
    return path

def _work_inventory(path):
    if path.is_symlink(): raise Blocked("symlink in restart work")
    if not path.exists(): return None
    if not path.is_dir(): raise Blocked("restart work is not a directory")
    result={}
    for p in sorted(path.rglob("*")):
        mode=p.lstat().st_mode
        rel=p.relative_to(path).as_posix()
        if stat.S_ISDIR(mode): result[rel]={"kind":"directory"}
        elif stat.S_ISREG(mode): result[rel]={"kind":"file","sha256":sha(p)}
        else: raise Blocked("nonregular entry in restart work")
    return result

def _restart_slots(packet):
    for ep in edition_packets(packet):
        dest=guard_dest(ep)
        if any(p.name!=".gitkeep" or p.is_symlink() for p in dest.iterdir()):
            raise Blocked("existing edition; restart would risk overwrite")

def _syncdir(path):
    fd=os.open(path,os.O_RDONLY)
    try:os.fsync(fd)
    finally:os.close(fd)

def _apply_restart(conn,state,tx):
    key=tx["key"];path=_path(state,key)
    if pending(state,key)!=tx: raise Blocked("restart journal changed")
    before=tx["row"]; packet=tx["packet"]
    fp=before["fingerprint"]
    if before["key"]!=key or packet["key"]!=key or packet["fingerprint"]!=fp or digest({k:v for k,v in packet.items() if k!="fingerprint"})!=fp:
        raise Blocked("restart packet identity mismatch")
    source=_checkpoint(state,key,fp).parent
    if not re.fullmatch(r"[0-9a-f]{32}",tx["archive_id"]):raise Blocked("invalid restart archive id")
    folder=_safe(state/"archive"/"recovery"/("restart-"+key+"-"+tx["archive_id"]),state)
    archived=_safe(folder/"work",state)
    receipt=_safe(folder/"receipt.json",state)
    current=_row(conn,key)
    after=(current is not None and all(current[k]==before[k] for k in ("key","packet","fingerprint","position"))
           and current["status"]=="PENDING" and current["attempts"]==0 and current["error"] is None)
    if current!=before and not after:raise Blocked("queue changed since restart intent")
    _restart_slots(packet)
    original=tx["work_inventory"]
    src=_work_inventory(source);dst=_work_inventory(archived)
    if original is None:
        if src is not None or dst is not None:raise Blocked("unexpected work appeared during restart")
    elif src==original and dst is None and current==before:
        if (source/"seal.json").exists() or (source/"seal.json").is_symlink():
            raise Blocked("sealed work cannot be restarted")
        folder.mkdir(parents=True,exist_ok=True)
        source.rename(archived)
        _syncdir(source.parent);_syncdir(folder)
        if _work_inventory(archived)!=original:raise Blocked("restart archive differs after rename")
    elif not (src is None and dst==original):
        raise Blocked("restart work/archive changed; preserve intent")
    if current==before:
        with conn:
            conn.execute("UPDATE jobs SET status='PENDING',attempts=0,error=NULL,updated=? WHERE key=?",(time.time(),key))
    if receipt.exists():
        if read(receipt)!=tx:raise Blocked("restart receipt collision")
    else:atomic_json(receipt,tx)
    path.unlink();_syncdir(path.parent)
    return {"ok":True,"topic_id":key,"status":"PENDING","archive":str(folder),
            "review":"NOT_RUN: explicit restart; normal workflow must validate, review and render"}

def begin_restart(conn,state,row):
    """Explicit same-fingerprint restart. Caller holds controller lock."""
    state=Path(state);key=row["key"];fp=row["fingerprint"]
    if row["status"] not in {"FAILED","BLOCKED"}:raise Blocked("restart requires failed or blocked job")
    if pending(state,key) is not None:raise Blocked("pending recovery transaction; replay first")
    packet=__import__("json").loads(row["packet"])
    if packet["key"]!=key or packet["fingerprint"]!=fp or digest({k:v for k,v in packet.items() if k!="fingerprint"})!=fp:
        raise Blocked("restart packet identity mismatch")
    _restart_slots(packet)
    source=_checkpoint(state,key,fp).parent
    if (source/"seal.json").exists() or (source/"seal.json").is_symlink():
        raise Blocked("sealed work cannot be restarted")
    tx={"kind":"restart","key":key,"row":row,"packet":packet,
        "archive_id":uuid.uuid4().hex,"work_inventory":_work_inventory(source)}
    atomic_json(_path(state,key),tx)
    return apply(conn,state,tx)
