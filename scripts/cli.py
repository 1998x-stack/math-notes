"""Local command entrypoint. Run from repository root: python -m scripts.cli."""
import argparse, concurrent.futures, contextlib, json, os, shutil, signal, sys, threading, time, uuid
from pathlib import Path
from .core import (HERE,STATE,ROOT,SKILL,config,plan,guard_dest,edition_packets,read,
                   Blocked,ContentFailure,Retryable,UnsafeRuntime,RunInterrupted,check_stop,atomic_json,digest,inventory,sha)
from . import queue_db as db
from . import progress
from .pi_runtime import Pi
from .sync import reconcile
from .workflow import execute
from .git_journal import Journal
from .recovery_ops import resume_exhausted, inspect_existing, recover_known_seal
from . import recovery_journal
from . import asset_lifecycle

@contextlib.contextmanager
def controller_lock():
    # POSIX advisory lock; released automatically after crashes. No second controller.
    import fcntl
    STATE.mkdir(parents=True,exist_ok=True)
    with (STATE/"controller.lock").open("a") as f:
        try: fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB)
        except BlockingIOError: raise Blocked("another controller is running")
        marker=STATE/"branch-migration-pending.json"
        if marker.exists() or marker.is_symlink():
            raise Blocked("pending branch migration; replay migration-apply or migration-rollback before queue changes")
        binding=STATE/"git-branch.json"
        if binding.is_symlink():raise Blocked("unsafe queue branch binding")
        if binding.exists():
            from .branch_migration import _git
            current=_git(ROOT,"symbolic-ref","--quiet","HEAD").decode().strip()
            if read(binding)!={"branch":current}:raise Blocked("local queue is bound to another branch; no queue mutation")
        yield

class RunState:
    """Thread-safe durable progress snapshot; never touches Git."""
    def __init__(self,selected,reused=(),source_changed=(),started_at=None,stop_event=None,max_workers=2):
        self.selected=list(selected); self.reused=list(reused); self.source_changed=list(source_changed)
        self.max_workers=max_workers
        self.started_at=started_at or progress.now(); self.fatal=None
        self.finished=False
        self.stop_event=stop_event
        self.lock=threading.Lock()
    def set_fatal(self,message):
        with self.lock:
            if not self.fatal: self.fatal=str(message)[:500]
            if self.stop_event is not None: self.stop_event.set()
    def update(self,conn):
        with self.lock:
            if self.finished: return
            progress.write_progress(conn,self.selected,reused=self.reused,source_changed=self.source_changed,
                                     started_at=self.started_at,fatal=self.fatal,max_workers=self.max_workers,
                                     stop_requested=self.stop_event is not None and self.stop_event.is_set())
    def finish(self,conn,stop_requested=False):
        with self.lock:
            self.finished=True
            return progress.write_report(conn,self.selected,reused=self.reused,source_changed=self.source_changed,
                                          started_at=self.started_at,fatal=self.fatal,max_workers=self.max_workers,
                                          finished=True,stop_requested=stop_requested)

def worker(allowed,c,pi,stop,run_state):
    with contextlib.closing(db.connect()) as conn:
        while not stop.is_set():
            row=db.claim(conn,allowed)
            if row is None: return
            key=row["key"]; packet=json.loads(row["packet"])
            run_state.update(conn)
            try:
                check_stop(stop)
                result=execute(conn,packet,c,pi)
                db.update(conn,key,result)
                print(key,result,flush=True)
            except RunInterrupted:
                stop.set(); db.release_interrupted(conn,key)
                print(key,"INTERRUPTED (checkpoints retained)",flush=True)
            except UnsafeRuntime as e:
                run_state.set_fatal(str(e))
                stop.set(); db.update(conn,key,"BLOCKED",str(e)[:2000]); print(key,"UNSAFE_RUNTIME",flush=True)
            except ContentFailure as e:
                db.update(conn,key,"BLOCKED",str(e)[:2000]); print(key,"BLOCKED_CONTENT",str(e)[:200],flush=True)
            except Retryable as e:
                # attempts in claimed row are the count BEFORE this attempt.
                status="PENDING" if row["attempts"]<c["infra_retries"] else "FAILED"
                if status=="PENDING": stop.wait(min(2**row["attempts"],30))
                db.update(conn,key,status,str(e)[:2000]); print(key,status,str(e)[:200],flush=True)
            except Blocked as e:
                db.update(conn,key,"BLOCKED",str(e)[:2000]); print(key,"BLOCKED",str(e)[:200],flush=True)
            except Exception as e:
                db.update(conn,key,"FAILED",f"{type(e).__name__}: {e}"[:2000])
                print(key,"FAILED",type(e).__name__,flush=True)
            run_state.update(conn)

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
    # Browser smoke: launch real local Chromium, no generation, API call or repo writes.
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path=shutil.which("chromium") or shutil.which("google-chrome"),headless=True)
        browser.close()
    pi=Pi(c,models); pi.doctor()
    print("doctor PASS (offline local checks only): catalog, slots, Chromium, Pi CLI and model registry; no API call",flush=True)
    return pi

def run_probe(c,models):
    journal=Journal(); journal.prepare()
    pi=doctor(c,models)
    pi.cleanup_orphans()
    pi.journal=journal
    payload={"task":{"topic_id":"PI-PROBE","fingerprint":digest(pi.model_config)},
             "probe":"Return exactly the JSON object requested by the probe prompt."}
    result=pi.call("probe",payload,STATE/"probe")
    print(json.dumps({"probe":"PASS","result":result,"model":c["model"]},ensure_ascii=False))
    return 0

def require_empty(packet):
    for ep in edition_packets(packet):
        if any(p.name!=".gitkeep" for p in guard_dest(ep).iterdir()): raise Blocked("existing edition; restart/replan would risk overwrite")

def parser():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--config",type=Path,default=None)
    p.add_argument("--models",type=Path,default=Path.home()/".pi/agent/models.json")
    sub=p.add_subparsers(dest="cmd",required=True)
    sub.add_parser("doctor")
    sub.add_parser("probe")
    for name in ("plan","run"):
        a=sub.add_parser(name)
        select=a.add_mutually_exclusive_group(required=True)
        select.add_argument("--all",action="store_true")
        select.add_argument("--topic")
        select.add_argument("--stage",choices=["primary","junior","senior","cross-level"])
        a.add_argument("--limit",type=int)
        a.add_argument("--dry-run",action="store_true")
        if name=="run":
            a.add_argument("--concurrency",type=int,choices=[1,2,3,4])
            a.add_argument("--resume",action="store_true",help="recover interrupted jobs (also default)")
            a.add_argument("--sync",action="store_true",help="reconcile current catalog/runner fingerprints for unpromoted empty-slot jobs; reuse completed seals")
    sub.add_parser("status")
    a=sub.add_parser("migration-preflight"); a.add_argument("--source-sha",required=True); a.add_argument("--target-sha",required=True)
    a=sub.add_parser("migration-apply"); a.add_argument("--source-sha",required=True); a.add_argument("--target-sha",required=True); a.add_argument("--plan-sha",required=True)
    a=sub.add_parser("migration-rollback"); a.add_argument("--plan-sha",required=True); a.add_argument("--receipt-sha",required=True)
    a=sub.add_parser("triage"); group=a.add_mutually_exclusive_group(required=True)
    group.add_argument("--all",action="store_true"); group.add_argument("--topic")
    a=sub.add_parser("inspect"); a.add_argument("--topic",required=True)
    a=sub.add_parser("retry"); a.add_argument("--key",required=True)
    recovery=a.add_mutually_exclusive_group()
    recovery.add_argument("--restart",action="store_true")
    recovery.add_argument("--repair",action="store_true",help="explicitly renew exhausted repair budget, preserving prior draft")
    a.add_argument("--candidate",type=Path,help="optional corrected full bilingual JSON; requires --repair")
    a=sub.add_parser("inspect-existing"); a.add_argument("--topic",required=True)
    a=sub.add_parser("recover-seal"); a.add_argument("--topic",required=True)
    a=sub.add_parser("adopt-existing"); a.add_argument("--topic",required=True)
    a=sub.add_parser("revise"); a.add_argument("--topic",required=True); a.add_argument("--candidate",type=Path,required=True)
    for name in ("apply-revision","reseal"):
        a=sub.add_parser(name); a.add_argument("--topic",required=True); a.add_argument("--revision",required=True)
    a=sub.add_parser("replan"); a.add_argument("--topic",required=True)
    a=sub.add_parser("verify"); group=a.add_mutually_exclusive_group(required=True); group.add_argument("--topic"); group.add_argument("--all",action="store_true")
    return p

def main(argv=None):
    a=parser().parse_args(argv); c=config(a.config)
    if a.cmd=="doctor":
        with controller_lock(): doctor(c,a.models)
        return 0
    if a.cmd=="probe":
        with controller_lock(): return run_probe(c,a.models)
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
            asset_lifecycle.assert_idle()
            journal=Journal(); journal.prepare()
            pi=doctor(c,a.models)
            pi.cleanup_orphans()
            pi.journal=journal
            reused=[]; source_changed=[]; sync_report=None
            with contextlib.closing(db.connect()) as conn:
                # Every run path verifies completed seals and protects unknown assets.
                # Only --sync may refresh genuinely changed unpromoted fingerprints.
                recovery_journal.replay_all(conn,STATE)
                sync_report=reconcile(conn,packets,refresh=bool(a.sync))
                db.recover(conn)
                reused=sync_report["reused"]; source_changed=sync_report["source_changed"]
            allowed={p["key"] for p in packets}
            stop=threading.Event()
            pi.stop_event=stop
            run_state=RunState(allowed,reused,source_changed,stop_event=stop,max_workers=c["concurrency"])
            with contextlib.closing(db.connect()) as conn: run_state.update(conn)
            # Keep the heartbeat alive while active calls drain after a signal.
            monitor=progress.ProgressMonitor(run_state,threading.Event(),db.connect).start()
            def on_signal(signum,frame):
                stop.set(); print("signal received: finish current call, checkpoint, then stop; no new model calls",flush=True)
            old_handlers={}
            for sig in (signal.SIGINT,signal.SIGTERM):
                try: old_handlers[sig]=signal.signal(sig,on_signal)
                except (ValueError,OSError): pass
            try:
                with concurrent.futures.ThreadPoolExecutor(max_workers=c["concurrency"]) as pool:
                    futures=[pool.submit(worker,allowed,c,pi,stop,run_state) for _ in range(c["concurrency"])]
                    for f in futures:
                        try: f.result()
                        except Exception as e:
                            run_state.set_fatal(f"controller worker failure: {type(e).__name__}: {e}")
                            stop.set(); print("controller worker failure; stopping",flush=True)
            finally:
                for sig,old in old_handlers.items():
                    try: signal.signal(sig,old)
                    except (ValueError,OSError): pass
                monitor.stop()
                with contextlib.closing(db.connect()) as conn:
                    final=run_state.finish(conn,stop_requested=stop.is_set())
            print(json.dumps({"sync":sync_report,"progress":{k:final[k] for k in ("total_selected","reused_count","works_remaining","status_counts","drained","all_completed","fatal")}},ensure_ascii=False,indent=2))
            return int(bool(run_state.fatal) or stop.is_set() or not final["all_completed"])
    if a.cmd in ("adopt-existing","revise","apply-revision","reseal"):
        with controller_lock(),contextlib.closing(db.connect()) as conn:
            packet=plan(c,a.topic)[0]
            if recovery_journal.pending(STATE,a.topic): raise Blocked("pending checkpoint recovery")
            journal=Journal(); journal.prepare()
            if a.cmd in ("adopt-existing","revise"):
                asset_lifecycle.assert_idle()
                pi=doctor(c,a.models); pi.cleanup_orphans(); pi.journal=journal
                result=asset_lifecycle.prepare(conn,packet,c,pi,journal,getattr(a,"candidate",None))
            elif a.cmd=="apply-revision":
                result=asset_lifecycle.apply_revision(conn,packet,a.revision,journal)
            else:
                result=asset_lifecycle.reseal(conn,packet,a.revision,journal)
            print(json.dumps(result,ensure_ascii=False,indent=2))
            return int(not result["ok"])
    if a.cmd in ("inspect-existing","recover-seal"):
        with controller_lock():
            packet=plan(c,a.topic)[0]
            if a.cmd=="inspect-existing": result=inspect_existing(packet,c)
            else:
                asset_lifecycle.assert_idle()
                with contextlib.closing(db.connect()) as conn: result=recover_known_seal(conn,packet,c)
            print(json.dumps(result,ensure_ascii=False,indent=2))
            return int(not result["ok"])
    if a.cmd=="retry":
        if a.candidate is not None and not a.repair:
            raise ValueError("--candidate requires --repair")
        with controller_lock(),contextlib.closing(db.connect()) as conn:
            asset_lifecycle.assert_idle()
            pending=recovery_journal.pending(STATE,a.key)
            if pending is not None:
                if pending.get("kind")=="restart":
                    if not a.restart: raise Blocked("pending restart transaction; use retry --restart")
                elif not a.repair: raise Blocked("pending repair transaction; use retry --repair")
                result=recovery_journal.apply(conn,STATE,pending)
                print(json.dumps(result,ensure_ascii=False,indent=2))
                return 0
            row=conn.execute("SELECT * FROM jobs WHERE key=?",(a.key,)).fetchone()
            if not row or row["status"] not in ("FAILED","BLOCKED"): raise ValueError("only FAILED/BLOCKED can be retried")
            if a.repair:
                packet=plan(c,a.key)[0]
                result=resume_exhausted(conn,dict(row),packet,c,a.candidate)
                print(json.dumps(result,ensure_ascii=False,indent=2))
                return 0
            if a.restart:
                result=recovery_journal.begin_restart(conn,STATE,dict(row))
                print(json.dumps(result,ensure_ascii=False,indent=2))
                return 0
            if not a.restart and "repair budget exhausted" in (row["error"] or ""):
                raise Blocked("repair budget exhausted; use retry --repair to preserve the draft or --restart to archive it")
            db.retry(conn,a.key)
        return 0
    if a.cmd=="replan":
        packet=plan(c,a.topic)[0]
        with controller_lock(),contextlib.closing(db.connect()) as conn:
            asset_lifecycle.assert_idle()
            if recovery_journal.pending(STATE,a.topic): raise Blocked("pending recovery transaction")
            require_empty(packet)
            row=conn.execute("SELECT * FROM jobs WHERE key=?",(a.topic,)).fetchone()
            if row:
                require_empty(json.loads(row["packet"]))
                if row["status"] in ("VERIFIED","MANUAL_REVIEW","VISUAL_SKIPPED"): raise Blocked("completed bundle cannot be replanned")
                if row["fingerprint"]==packet["fingerprint"]: raise ValueError("unchanged plan; use retry --restart")
                atomic_json(STATE/"archive"/(a.topic+"-"+uuid.uuid4().hex+".json"),dict(row))
                with conn:
                    conn.execute("UPDATE jobs SET packet=?,fingerprint=?,status='PENDING',attempts=0,updated=?,error=NULL WHERE key=?",
                                 (json.dumps(packet,ensure_ascii=False),packet["fingerprint"],time.time(),a.topic))
            else: db.enqueue(conn,[packet])
        return 0
    if a.cmd=="verify":
        with controller_lock(),contextlib.closing(db.connect()) as conn:
            rows=[dict(r) for r in conn.execute("SELECT * FROM jobs WHERE status IN ('VERIFIED','MANUAL_REVIEW','VISUAL_SKIPPED')") if not a.topic or r["key"]==a.topic]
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
        with contextlib.closing(db.connect_readonly()) as conn:
            view=progress.status_view(conn)
        print(json.dumps(view,ensure_ascii=False,indent=2))
        print("progress.json + live SQLite queue only; Git was not consulted",file=sys.stderr)
        return 0
    if a.cmd=="migration-rollback":
        from .branch_migration import rollback
        print(json.dumps(rollback(a.plan_sha,a.receipt_sha),ensure_ascii=False,indent=2)); return 0
    if a.cmd=="migration-apply":
        from .branch_migration import apply
        print(json.dumps(apply(a.source_sha,a.target_sha,a.plan_sha),ensure_ascii=False,indent=2)); return 0
    if a.cmd=="migration-preflight":
        from .branch_migration import preflight
        result=preflight(a.source_sha,a.target_sha)
        print(json.dumps(result,ensure_ascii=False,indent=2)); return int(not result["eligible_for_next_phase"])
    if a.cmd=="triage":
        from .triage import inspect
        print(json.dumps(inspect(a.topic,c["repair_rounds"]),ensure_ascii=False,indent=2)); return 0
    if a.cmd=="inspect":
        with contextlib.closing(db.connect_readonly()) as conn:
            rows=[dict(r) for r in conn.execute("SELECT * FROM jobs WHERE key=?", (a.topic,))]
        print(json.dumps(rows,ensure_ascii=False,indent=2)); return 0

if __name__=="__main__":
    try: sys.exit(main())
    except (Blocked,ValueError,RuntimeError) as e:
        print("ERROR:",e,file=sys.stderr); sys.exit(2)
