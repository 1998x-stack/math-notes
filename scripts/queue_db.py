"""Durable single-controller queue; workers use separate SQLite connections."""
import sqlite3, time
from .core import canonical, STATE, Blocked
from pathlib import Path
DB=STATE/"jobs.sqlite3"
DONE={"VERIFIED","MANUAL_REVIEW","VISUAL_SKIPPED","REUSED"}

def connect_readonly(path=DB):
    """Monitoring must not create an empty queue or run schema/journal migrations."""
    path=Path(path).resolve()
    if not path.is_file(): raise Blocked("production queue absent; no state was created")
    c=sqlite3.connect(path.as_uri()+"?mode=ro",uri=True,timeout=30)
    c.row_factory=sqlite3.Row
    return c

def connect(path=DB):
    path.parent.mkdir(parents=True,exist_ok=True)
    c=sqlite3.connect(path,timeout=30)
    c.row_factory=sqlite3.Row
    c.execute("PRAGMA journal_mode=WAL")
    c.execute("""CREATE TABLE IF NOT EXISTS jobs (
      key TEXT PRIMARY KEY, packet TEXT NOT NULL, fingerprint TEXT NOT NULL,
      status TEXT NOT NULL, attempts INTEGER NOT NULL DEFAULT 0,
      position INTEGER NOT NULL, updated REAL NOT NULL, error TEXT)""")
    return c

def enqueue(c, packets):
    """Explicit replan helper only. Run paths must use sync.reconcile so completed
    seals and unknown assets are verified even without --sync."""
    with c:
        offset=c.execute("SELECT COALESCE(MAX(position),-1)+1 FROM jobs").fetchone()[0]
        for n,p in enumerate(packets,offset):
            old=c.execute("SELECT fingerprint,status FROM jobs WHERE key=?",(p["key"],)).fetchone()
            if old:
                # Completed/reused work is never regenerated merely because the runner
                # or catalog fingerprint moved; sync verifies its seal separately.
                if old["status"] in DONE: continue
                if old["fingerprint"]!=p["fingerprint"]:
                    raise ValueError("changed input for "+p["key"]+"; use run --sync or inspect/reset explicitly")
                continue
            c.execute("INSERT INTO jobs VALUES(?,?,?,?,?,?,?,?)",(p["key"],canonical(p),p["fingerprint"],"PENDING",0,n,time.time(),None))

def recover(c):
    with c:
        c.execute("UPDATE jobs SET status='PENDING',error='interrupted; resume checkpoints' WHERE status IN ('RUNNING','GENERATING','RENDERING','REVIEWING','REPAIRING','PROMOTING')")

def claim(c, allowed):
    if not allowed: return None
    c.execute("BEGIN IMMEDIATE")
    try:
        rows=c.execute("SELECT * FROM jobs WHERE status='PENDING' ORDER BY position,key").fetchall()
        row=next((r for r in rows if r["key"] in allowed),None)
        if row:
            c.execute("UPDATE jobs SET status='RUNNING',attempts=attempts+1,updated=? WHERE key=?",(time.time(),row["key"]))
        c.commit()
        return dict(row) if row else None
    except BaseException:
        c.rollback(); raise

def update(c,key,status,error=None):
    with c:
        c.execute("UPDATE jobs SET status=?,error=?,updated=? WHERE key=?",(status,error,time.time(),key))

def retry(c, key):
    with c:
        row=c.execute("SELECT status FROM jobs WHERE key=?",(key,)).fetchone()
        if not row or row["status"] not in ("FAILED","BLOCKED"): raise ValueError("only FAILED/BLOCKED can be retried")
        c.execute("UPDATE jobs SET status='PENDING',attempts=0,error=NULL WHERE key=?",(key,))

def release_interrupted(c, key):
    """Keep checkpoints and refund this claim; stopping must not spend infra retries."""
    with c:
        c.execute("UPDATE jobs SET status='PENDING',attempts=MAX(0,attempts-1),"
                  "error='stop requested; resume checkpoints',updated=? WHERE key=?",
                  (time.time(),key))
