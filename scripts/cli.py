"""Local command entrypoint. Run from repository root: python -m scripts.cli."""
import argparse, concurrent.futures, contextlib, json, os, shutil, sys
from pathlib import Path
from .core import HERE,STATE,ROOT,SKILL,config,plan,guard_dest,read,Blocked,Retryable
from . import queue_db as db
from .pi_runtime import Pi
from .workflow import execute

@contextlib.contextmanager
def controller_lock():
    # POSIX advisory lock; released automatically after crashes. No second controller.
    import fcntl
    STATE.mkdir(parents=True,exist_ok=True)
    with (STATE/"controller.lock").open("a") as f:
        try: fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB)
        except BlockingIOError: raise Blocked("another controller is running")
        yield

def worker(allowed,c,pi):
    with contextlib.closing(db.connect()) as conn:
        while True:
            row=db.claim(conn,allowed)
            if row is None: return
            key=row["key"]; packet=json.loads(row["packet"])
            try:
                result=execute(conn,packet,c,pi)
                db.update(conn,key,result)
                print(key,result,flush=True)
            except Retryable as e:
                # attempts in claimed row are the count BEFORE this attempt.
                status="PENDING" if row["attempts"]<c["infra_retries"] else "FAILED"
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
    for p in plan(c): guard_dest(p)
    # Browser smoke: launch real Chromium, no generation or repo writes.
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path=shutil.which("chromium") or shutil.which("google-chrome"),headless=True)
        browser.close()
    pi=Pi(c,models); pi.doctor()
    print("doctor PASS: catalog, slots, Chromium, Pi CLI and model registry (no API call; actual high/image support unverified)")
    return pi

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
        a.add_argument("--all-editions",action="store_true")
        a.add_argument("--limit",type=int)
        a.add_argument("--language",choices=["zh-CN","en","en-GB"])
        a.add_argument("--platform",choices=["xiaohongshu","douyin","wechat"])
        a.add_argument("--dry-run",action="store_true")
        if name=="run":
            a.add_argument("--concurrency",type=int,choices=[1,2])
            a.add_argument("--resume",action="store_true",help="recover interrupted jobs (also default)")
    sub.add_parser("status")
    a=sub.add_parser("inspect"); a.add_argument("--topic",required=True)
    a=sub.add_parser("retry"); a.add_argument("--key",required=True)
    return p

def main(argv=None):
    a=parser().parse_args(argv); c=config(a.config)
    if a.cmd=="doctor": doctor(c,a.models); return 0
    if a.cmd in ("plan","run"):
        for k in ("language","platform","concurrency"):
            v=getattr(a,k,None)
            if v is not None: c[k]=v
        packets=plan(c,a.topic,a.stage,a.all_editions)
        if a.limit is not None:
            if a.limit<1: raise ValueError("limit must be positive")
            packets=packets[:a.limit]
        if a.cmd=="plan" or a.dry_run:
            print(json.dumps({"count":len(packets),"jobs":[{"key":p["key"],"dest":p["dest"],"fingerprint":p["fingerprint"]} for p in packets]},ensure_ascii=False,indent=2))
            return 0
        with controller_lock():
            pi=doctor(c,a.models)
            with contextlib.closing(db.connect()) as conn:
                db.enqueue(conn,packets); db.recover(conn)
            allowed={p["key"] for p in packets}
            with concurrent.futures.ThreadPoolExecutor(max_workers=c["concurrency"]) as pool:
                futures=[pool.submit(worker,allowed,c,pi) for _ in range(c["concurrency"])]
                for f in futures: f.result()
            with contextlib.closing(db.connect()) as conn:
                selected=[r["status"] for r in conn.execute("SELECT key,status FROM jobs") if r["key"] in allowed]
            return int(any(s in ("FAILED","BLOCKED") for s in selected))
    if a.cmd=="retry":
        with controller_lock(),contextlib.closing(db.connect()) as conn: db.retry(conn,a.key)
        return 0
    if a.cmd=="status":
        with contextlib.closing(db.connect()) as conn:
            print(json.dumps(dict(conn.execute("SELECT status,count(*) FROM jobs GROUP BY status").fetchall()),indent=2))
        return 0
    if a.cmd=="inspect":
        with contextlib.closing(db.connect()) as conn:
            rows=[dict(r) for r in conn.execute("SELECT * FROM jobs WHERE key LIKE ?",(a.topic+":%",))]
        print(json.dumps(rows,ensure_ascii=False,indent=2)); return 0

if __name__=="__main__":
    try: sys.exit(main())
    except (Blocked,ValueError,RuntimeError) as e:
        print("ERROR:",e,file=sys.stderr); sys.exit(2)
