"""Local command entrypoint. Run from repository root: python -m scripts.cli."""
import argparse, concurrent.futures, contextlib, json, os, shutil, sys, threading, time, uuid
from pathlib import Path
from .core import HERE,STATE,ROOT,SKILL,config,plan,guard_dest,edition_packets,read,Blocked,Retryable,UnsafeRuntime,atomic_json,inventory,sha
from . import queue_db as db
from .pi_runtime import Pi
from .workflow import execute
from .git_journal import Journal

@contextlib.contextmanager
def controller_lock():
    # POSIX advisory lock; released automatically after crashes. No second controller.
    import fcntl
    STATE.mkdir(parents=True,exist_ok=True)
    with (STATE/"controller.lock").open("a") as f:
        try: fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB)
        except BlockingIOError: raise Blocked("another controller is running")
        yield

def worker(allowed,c,pi,stop):
    with contextlib.closing(db.connect()) as conn:
        while not stop.is_set():
            row=db.claim(conn,allowed)
            if row is None: return
            key=row["key"]; packet=json.loads(row["packet"])
            try:
                result=execute(conn,packet,c,pi)
                db.update(conn,key,result)
                print(key,result,flush=True)
            except UnsafeRuntime as e:
                stop.set(); db.update(conn,key,"BLOCKED",str(e)[:2000]); print(key,"UNSAFE_RUNTIME",flush=True)
            except Retryable as e:
                # attempts in claimed row are the count BEFORE this attempt.
                status="PENDING" if row["attempts"]<c["infra_retries"] else "FAILED"
                if status=="PENDING": time.sleep(min(2**row["attempts"],30))
                db.update(conn,key,status,str(e)[:2000]); print(key,status,str(e)[:200],flush=True)
            except Blocked as e:
                db.update(conn,key,"BLOCKED",str(e)[:2000]); print(key,"BLOCKED",str(e)[:200],flush=True)
            except Exception as e:
                db.update(conn,key,"FAILED",f"{type(e).__name__}: {e}"[:2000])
                print(key,"FAILED",type(e).__name__,flush=True)

def doctor(c,models):
    if not shutil.which("docker"): raise Blocked("Docker required; no unsafe host fallback")
    import jsonschema
    from PIL import Image
    from playwright.sync_api import sync_playwright
    import catalog
    rows=catalog.load()
    catalog.views(rows)
    # main adds the authoritative JSON Schema 2020-12 / format check.
    from jsonschema import Draft202012Validator, FormatChecker
    schema=read(ROOT/"schemas/topic.schema.json")
    Draft202012Validator.check_schema(schema)
    validator=Draft202012Validator(schema,format_checker=FormatChecker())
    for row in rows: validator.validate(row)
    for p in plan(c):
        for e in edition_packets(p): guard_dest(e)
    # Browser smoke: launch real Chromium, no generation or repo writes.
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path=shutil.which("chromium") or shutil.which("google-chrome"),headless=True)
        browser.close()
    pi=Pi(c,models); pi.doctor()
    print("doctor PASS: catalog, slots, Chromium, Pi CLI and model registry (no API call; actual high/image support unverified)")
    return pi

def require_empty(packet):
    for ep in edition_packets(packet):
        if any(p.name!=".gitkeep" for p in guard_dest(ep).iterdir()): raise Blocked("existing edition; restart/replan would risk overwrite")

def parser():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--config",type=Path,default=None)
    p.add_argument("--models",type=Path,default=Path.home()/".pi/agent/models.json")
    sub=p.add_subparsers(dest="cmd",required=True)
    sub.add_parser("doctor")
    for name in ("plan","run"):
        a=sub.add_parser(name)
        select=a.add_mutually_exclusive_group(required=True)
        select.add_argument("--all",action="store_true")
        select.add_argument("--topic")
        select.add_argument("--stage",choices=["primary","junior","senior","cross-level"])
        a.add_argument("--limit",type=int)
        a.add_argument("--dry-run",action="store_true")
        if name=="run":
            a.add_argument("--concurrency",type=int,choices=[1,2])
            a.add_argument("--resume",action="store_true",help="recover interrupted jobs (also default)")
    sub.add_parser("status")
    a=sub.add_parser("inspect"); a.add_argument("--topic",required=True)
    a=sub.add_parser("retry"); a.add_argument("--key",required=True); a.add_argument("--restart",action="store_true")
    a=sub.add_parser("replan"); a.add_argument("--topic",required=True)
    a=sub.add_parser("verify"); group=a.add_mutually_exclusive_group(required=True); group.add_argument("--topic"); group.add_argument("--all",action="store_true")
    return p

def main(argv=None):
    a=parser().parse_args(argv); c=config(a.config)
    if a.cmd=="doctor":
        with controller_lock(): doctor(c,a.models)
        return 0
    if a.cmd in ("plan","run"):
        for k in ("concurrency",):
            v=getattr(a,k,None)
            if v is not None: c[k]=v
        packets=plan(c,a.topic,a.stage)
        if a.limit is not None:
            if a.limit<1: raise ValueError("limit must be positive")
            packets=packets[:a.limit]
        if a.cmd=="plan" or a.dry_run:
            print(json.dumps({"topics":len(packets),"editions":6*len(packets),"jobs":[{"key":p["key"],"editions":p["editions"],"fingerprint":p["fingerprint"]} for p in packets]},ensure_ascii=False,indent=2))
            return 0
        with controller_lock():
            journal=Journal(); journal.prepare()
            pi=doctor(c,a.models)
            pi.cleanup_orphans()
            pi.journal=journal
            with contextlib.closing(db.connect()) as conn:
                db.enqueue(conn,packets); db.recover(conn)
            allowed={p["key"] for p in packets}
            stop=threading.Event()
            with concurrent.futures.ThreadPoolExecutor(max_workers=c["concurrency"]) as pool:
                futures=[pool.submit(worker,allowed,c,pi,stop) for _ in range(c["concurrency"])]
                for f in futures: f.result()
            with contextlib.closing(db.connect()) as conn:
                selected=[r["status"] for r in conn.execute("SELECT key,status FROM jobs") if r["key"] in allowed]
            return int(stop.is_set() or any(s not in ("VERIFIED","MANUAL_REVIEW") for s in selected))
    if a.cmd=="retry":
        with controller_lock(),contextlib.closing(db.connect()) as conn:
            row=conn.execute("SELECT * FROM jobs WHERE key=?",(a.key,)).fetchone()
            if not row or row["status"] not in ("FAILED","BLOCKED"): raise ValueError("only FAILED/BLOCKED can be retried")
            if a.restart:
                packet=json.loads(row["packet"])
                require_empty(packet)
                work=STATE/"work"/row["key"]/row["fingerprint"]
                if work.exists():
                    archived=STATE/"archive"/(row["key"]+"-"+uuid.uuid4().hex)
                    archived.parent.mkdir(parents=True,exist_ok=True)
                    work.rename(archived)
            db.retry(conn,a.key)
        return 0
    if a.cmd=="replan":
        packet=plan(c,a.topic)[0]
        with controller_lock(),contextlib.closing(db.connect()) as conn:
            require_empty(packet)
            row=conn.execute("SELECT * FROM jobs WHERE key=?",(a.topic,)).fetchone()
            if row:
                require_empty(json.loads(row["packet"]))
                if row["status"] in ("VERIFIED","MANUAL_REVIEW"): raise Blocked("completed bundle cannot be replanned")
                if row["fingerprint"]==packet["fingerprint"]: raise ValueError("unchanged plan; use retry --restart")
                atomic_json(STATE/"archive"/(a.topic+"-"+uuid.uuid4().hex+".json"),dict(row))
                with conn:
                    conn.execute("UPDATE jobs SET packet=?,fingerprint=?,status='PENDING',attempts=0,updated=?,error=NULL WHERE key=?",
                                 (json.dumps(packet,ensure_ascii=False),packet["fingerprint"],time.time(),a.topic))
            else: db.enqueue(conn,[packet])
        return 0
    if a.cmd=="verify":
        with controller_lock(),contextlib.closing(db.connect()) as conn:
            rows=[dict(r) for r in conn.execute("SELECT * FROM jobs WHERE status IN ('VERIFIED','MANUAL_REVIEW')") if not a.topic or r["key"]==a.topic]
            if a.topic and not rows: raise ValueError("no completed bundle for topic")
            failed=0
            for row in rows:
                try:
                    packet=json.loads(row["packet"])
                    expected=read(STATE/"work"/row["key"]/row["fingerprint"]/"seal.json")
                    for ep in edition_packets(packet):
                        dest=guard_dest(ep); hashes={}
                        for path in dest.rglob("*"):
                            if path.is_symlink(): raise Blocked("symlink")
                            if path.is_file() and path.name!=".gitkeep": hashes[path.relative_to(dest).as_posix()]=sha(path)
                        if hashes!=expected[ep["variant"]]: raise Blocked("changed or incomplete edition "+ep["variant"])
                    print(row["key"],"MATCH",flush=True)
                except (Blocked,ValueError,OSError,KeyError) as e:
                    failed+=1; print(row["key"],"CHANGED",str(e),flush=True)
            print(json.dumps({"checked_topics":len(rows),"changed_topics":failed}))
            return int(failed>0)
    if a.cmd=="status":
        with contextlib.closing(db.connect()) as conn:
            print(json.dumps(dict(conn.execute("SELECT status,count(*) FROM jobs GROUP BY status").fetchall()),indent=2))
        return 0
    if a.cmd=="inspect":
        with contextlib.closing(db.connect()) as conn:
            rows=[dict(r) for r in conn.execute("SELECT * FROM jobs WHERE key=?", (a.topic,))]
        print(json.dumps(rows,ensure_ascii=False,indent=2)); return 0

if __name__=="__main__":
    try: sys.exit(main())
    except (Blocked,ValueError,RuntimeError) as e:
        print("ERROR:",e,file=sys.stderr); sys.exit(2)
