"""Explicit full-catalog reconciliation. Never rewrites completed or unknown assets."""
from __future__ import annotations
import json, time, uuid
from pathlib import Path
from .core import (STATE, Blocked, atomic_json, canonical, edition_packets, guard_dest,
                   inventory, read)

from .checkpoint_migration import preserve_on_sync, compatible, checkpoint_state
from . import recovery_journal

DONE={"VERIFIED","MANUAL_REVIEW","VISUAL_SKIPPED","REUSED"}

def _slots(packet,missing_ok=False):
    """Return (empty, nonempty variants, safe error). Unknown paths count as non-empty."""
    empty=True; nonempty=[]
    try:
        for ep in edition_packets(packet):
            try:
                dest=guard_dest(ep)
            except Blocked as e:
                if missing_ok and "missing or invalid scaffold" in str(e): continue
                raise
            files=[p.name for p in dest.iterdir() if p.name!=".gitkeep"]
            if files: empty=False; nonempty.append(ep["variant"])
    except (Blocked,OSError,ValueError,KeyError) as e:
        return False,[],"cannot inspect slots: "+str(e)[:300]
    return empty,nonempty,""

def _seals(key):
    return sorted((STATE/"work"/key).glob("*/seal.json"))

def _seal_matches(packet,seal):
    try:
        expected=read(seal)
        if not isinstance(expected,dict): return False,"seal is not an object"
        variants=set()
        for ep in edition_packets(packet):
            v=ep["variant"]; variants.add(v)
            if v not in expected: return False,"seal missing "+v
            actual=inventory(guard_dest(ep),ignore_gitkeep=True)
            if actual!=expected[v]: return False,"slot differs from seal: "+v
        if set(expected)!=variants: return False,"seal has unexpected variants"
        return True,""
    except (Blocked,OSError,ValueError,KeyError) as e:
        return False,"cannot verify seal: "+str(e)[:300]

def _archive(key,row=None,move_work=False,reason=""):
    target=STATE/"archive"/"sync"/(key+"-"+uuid.uuid4().hex)
    target.mkdir(parents=True,exist_ok=False)
    if row is not None: atomic_json(target/"job.json",dict(row))
    if move_work:
        work=STATE/"work"/key
        if work.exists():
            work.rename(target/"work")
    atomic_json(target/"note.json",{"key":key,"reason":reason,"archived_at":time.time()})
    return target

def _insert(conn,packet,status,error=None):
    pos=conn.execute("SELECT COALESCE(MAX(position),-1)+1 FROM jobs").fetchone()[0]
    conn.execute("INSERT INTO jobs VALUES(?,?,?,?,?,?,?,?)",
                 (packet["key"],canonical(packet),packet["fingerprint"],status,0,pos,time.time(),error))

def _flag_source_changed(report,key,old,packet):
    if old.get("source_hash")!=packet.get("source_hash"):
        report["source_changed"].append(key)
        atomic_json(STATE/"sync"/"source-changed"/ (key+".json"),
                    {"key":key,"old_source_hash":old.get("source_hash"),
                     "new_source_hash":packet.get("source_hash"),"at":time.time()})

def reconcile(conn,packets,refresh=False):
    """Verify completed seals, preserve unchanged jobs, and optionally refresh changed inputs.

    Without ``refresh`` (normal ``run``), an unpromoted job whose fingerprint changed is an
    error: it needs an explicit ``run --sync``.  With ``refresh`` only genuinely changed
    fingerprints whose old and current six slots are all empty are archived and re-queued.
    Same-fingerprint jobs keep their status, attempts, packet and checkpoints exactly so a
    resumed ``run --all --sync`` never destroys work.  Interrupted active statuses are
    recovered separately by ``queue_db.recover``; a sealed partial PROMOTING job therefore
    reaches ``workflow.execute``'s normal seal-promotion resume path.
    """
    report={"reused":[],"source_changed":[],"refreshed":[],"added":[],"blocked":[]}
    changed_without_refresh=[]
    for packet in packets:
        key=packet["key"]
        row=conn.execute("SELECT * FROM jobs WHERE key=?",(key,)).fetchone()
        if row:
            row=dict(row); old=json.loads(row["packet"])
            if row["status"] in DONE:
                match=None
                seal=STATE/"work"/key/row["fingerprint"]/"seal.json"
                if seal.is_file() and not seal.is_symlink() and _seal_matches(old,seal)[0]: match=seal
                if match is None:
                    _archive(key,row,move_work=False,reason="completed slot differs from seal")
                    with conn:
                        conn.execute("UPDATE jobs SET status='BLOCKED',error=?,updated=? WHERE key=?",
                                     ("completed bundle slots differ from recorded seal; protected, manual inspection required",time.time(),key))
                    report["blocked"].append({"key":key,"reason":"completed seal mismatch"})
                    _flag_source_changed(report,key,old,packet)
                    continue
                report["reused"].append(key)
                _flag_source_changed(report,key,old,packet)
                continue
            if row["fingerprint"]!=packet["fingerprint"]:
                if preserve_on_sync(row):
                    report["blocked"].append({"key":key,"reason":"exhausted checkpoint preserved; explicit retry --repair required"})
                    continue
                if not refresh:
                    # Never silently mix changed task inputs with an old checkpoint.
                    changed_without_refresh.append(key)
                    continue
                current_empty,current_nonempty,current_error=_slots(packet)
                old_empty,old_nonempty,old_error=_slots(old,missing_ok=True)
                if current_error or old_error or not current_empty or not old_empty:
                    reason=current_error or old_error or "existing slot: "+",".join(old_nonempty or current_nonempty)
                    _archive(key,row,move_work=False,reason="unpromoted existing assets")
                    with conn:
                        conn.execute("UPDATE jobs SET status='BLOCKED',error=?,updated=? WHERE key=?",
                                     ("existing unpromoted assets without matched seal; protected, manual inspection required ("+reason[:300]+")",time.time(),key))
                    report["blocked"].append({"key":key,"reason":reason[:300]})
                    continue
                # Carry unsealed compatible drafts without resetting attempts, status
                # or budget. Invalid/changed-input work stays subject to explicit sync.
                source=STATE/"work"/key/row["fingerprint"]
                target=STATE/"work"/key/packet["fingerprint"]
                if (source/"seal.json").exists() or (source/"seal.json").is_symlink():
                    raise Blocked("sealed old work must use original promotion recovery before fingerprint refresh")
                cp=source/"checkpoint.json"
                if compatible(old,packet) and cp.is_file() and not cp.is_symlink() and not (source/"seal.json").exists():
                    before=read(cp)
                    try: state=checkpoint_state(before)
                    except Blocked: state=None
                    if state is not None and (state["candidate"] is not None or state["previous"] is not None):
                        if target.exists():
                            raise Blocked("new fingerprint work already exists; inspect first")
                        saved=_archive(key,row,move_work=False,reason="preserve compatible checkpoint")
                        atomic_json(saved/"checkpoint.json",before)
                        recovery_journal.begin(conn,STATE,row,packet,state,None,saved,before["round"],
                                               status=row["status"],error=row["error"],attempts=row["attempts"])
                        report["refreshed"].append(key)
                        continue
                # Preserve old fingerprint work in place until a separate explicit GC.
                # Moving it before SQLite commits creates a crash window; retaining
                # it also keeps old seals, logs and candidate evidence addressable.
                if target.exists() or target.is_symlink():
                    raise Blocked("new fingerprint work already exists; inspect first")
                _archive(key,row,move_work=False,reason="refresh old fingerprint; retain original work in place")
                with conn:
                    conn.execute("UPDATE jobs SET packet=?,fingerprint=?,status='PENDING',attempts=0,error=NULL,updated=? WHERE key=?",
                                 (canonical(packet),packet["fingerprint"],time.time(),key))
                report["refreshed"].append(key)
                continue
            # Same inputs: preserve the job exactly (including terminal failures and
            # attempts/checkpoints). Do not inspect slots here, because a partial sealed
            # promotion must resume through execute()'s seal path instead of being blocked.
            continue
        else:
            empty,nonempty,error=_slots(packet)
            if not empty or error:
                reason=error or "existing slot: "+",".join(nonempty)
                with conn:
                    _insert(conn,packet,"BLOCKED","existing note without known seal; protected, manual inspection required ("+reason[:300]+")")
                _archive(key,None,move_work=False,reason="unknown existing assets")
                report["blocked"].append({"key":key,"reason":reason[:300]})
            else:
                with conn: _insert(conn,packet,"PENDING")
                report["added"].append(key)
    if changed_without_refresh:
        raise ValueError("changed input for "+", ".join(changed_without_refresh)+ "; use run --sync or inspect/reset explicitly")
    return report
