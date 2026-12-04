"""Durable checkpoint/queue transition; replay under controller_lock.

A journal is written before replacing a checkpoint. SQLite and files are not
one atomic transaction: replay accepts only the recorded before/after values.
Never remove receipts or recover by guessing.
"""
from pathlib import Path
import os, re, time
from .core import Blocked, atomic_json, canonical, digest, read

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
            and row["error"]==tx["error"] and row["packet"]==canonical(tx["packet"]))

def apply(conn,state,tx):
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
    receipt=Path(state)/"archive"/"recovery"/("transaction-"+digest(tx)+".json")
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
