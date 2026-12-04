"""Durable, credential-free run progress and final report for the controller."""
from __future__ import annotations
import contextlib
import threading
from collections import Counter
from datetime import datetime, timezone
from .core import STATE, atomic_json, read
from . import usage

DONE={"VERIFIED","MANUAL_REVIEW","VISUAL_SKIPPED","REUSED"}
ACTIVE={"RUNNING","GENERATING","RENDERING","REVIEWING","REPAIRING","PROMOTING"}
PENDING="PENDING"
# Bounded monitor cadence. Tests may pass a much smaller explicit interval.
MONITOR_INTERVAL=1.0

def now():
    return datetime.now(timezone.utc).isoformat()

def snapshot(conn, selected, *, reused=(), source_changed=(), started_at=None,
             finished=False, fatal=None, stop_requested=False):
    selected=list(dict.fromkeys(selected))
    wanted=set(selected)
    rows={r["key"]:dict(r) for r in conn.execute("SELECT key,status,attempts,error,updated FROM jobs") if r["key"] in wanted}
    for key in selected:
        rows.setdefault(key,{"key":key,"status":"MISSING","attempts":0,"error":None,"updated":None})
    counts=Counter(rows[k]["status"] for k in selected)
    active=[{"key":k,"status":rows[k]["status"]} for k in selected if rows[k]["status"] in ACTIVE]
    errors=[{"key":k,"status":rows[k]["status"],"error":(rows[k]["error"] or "")[:500]}
            for k in selected if rows[k]["status"] in ("FAILED","BLOCKED") and rows[k]["error"]]
    done=sum(counts[s] for s in DONE)
    remaining=sum(1 for k in selected if rows[k]["status"] not in DONE)
    queue_updated=max((rows[k].get("updated") or 0 for k in selected),default=0)
    drained=not any(rows[k]["status"] in ACTIVE or rows[k]["status"]==PENDING for k in selected)
    all_completed=remaining==0
    return {
        "schema_version":1,
        "started_at":started_at,
        "updated_at":now(),
        "finished_at":now() if finished else None,
        "finished":bool(finished),
        "drained":drained,
        "stop_requested":bool(stop_requested),
        "fatal":fatal,
        "total_selected":len(selected),
        "selected_topics":selected,
        "reused_count":len(set(reused)),
        "reused":list(dict.fromkeys(reused)),
        "source_changed":list(dict.fromkeys(source_changed)),
        "works_remaining":remaining,
        "done_count":done,
        "all_completed":all_completed,
        "status_counts":dict(sorted(counts.items())),
        "queue_updated_at":queue_updated,
        "active_topics":active,
        "errors":errors,
        "calls":usage.summary(wanted),
        "limits":{"max_workers":2,"controller":1},
    }

def write_progress(conn, selected, **kw):
    data=snapshot(conn,selected,**kw)
    atomic_json(STATE/"progress.json",data)
    return data

def write_report(conn, selected, **kw):
    data=snapshot(conn,selected,**kw)
    atomic_json(STATE/"progress.json",data)
    atomic_json(STATE/"run-report.json",data)
    return data

def load():
    p=STATE/"progress.json"
    return read(p) if p.is_file() else None

def status_view(conn, saved=None):
    """Return saved progress plus a live-queue view when the saved snapshot is stale.

    ``status`` must not silently show an earlier run while SQLite has newer phases or
    statuses. No Git access is performed here.
    """
    if saved is None: saved=load()
    if saved is None:
        rows=[dict(r) for r in conn.execute("SELECT key,status,attempts,error,updated FROM jobs")]
        counts=Counter(r["status"] for r in rows)
        active=[{"key":r["key"],"status":r["status"]} for r in rows if r["status"] in ACTIVE]
        return {"progress":None,"stale":False,
                "live":{"total_jobs":len(rows),"status_counts":dict(sorted(counts.items())),
                        "active_topics":active}}
    selected=saved.get("selected_topics")
    if not isinstance(selected,list):
        rows=[dict(r) for r in conn.execute("SELECT key,status,attempts,error,updated FROM jobs")]
        counts=Counter(r["status"] for r in rows)
        live={"total_jobs":len(rows),"status_counts":dict(sorted(counts.items()))}
        stale=bool(live["status_counts"]) and live["status_counts"]!=saved.get("status_counts")
        return {"progress":saved,"stale":stale,"live":live}
    live=snapshot(conn,selected,
                  reused=saved.get("reused",[]),source_changed=saved.get("source_changed",[]),
                  started_at=saved.get("started_at"),finished=saved.get("finished",False),
                  fatal=saved.get("fatal"),stop_requested=saved.get("stop_requested",False))
    stale=any(live.get(k)!=saved.get(k) for k in
              ("status_counts","works_remaining","active_topics","errors",
               "calls","queue_updated_at"))
    return {"progress":saved,"stale":stale,"live":live if stale else None}

class ProgressMonitor:
    """Bounded-interval progress writer on its own SQLite connection.

    It never touches Git and never shares the controller/worker connections. The
    RunState lock serializes snapshot writes; stop() sets the shared stop event and
    joins the thread so the final report is written only after the monitor exits.
    """
    def __init__(self, run_state, stop_event, connect, interval=None):
        self.run_state=run_state; self.stop_event=stop_event; self.connect=connect
        self.interval=MONITOR_INTERVAL if interval is None else max(0.01,float(interval))
        self.thread=None; self.error=None

    def start(self):
        self.thread=threading.Thread(target=self._run,name="progress-monitor",daemon=True)
        self.thread.start()
        return self

    def _run(self):
        try:
            with contextlib.closing(self.connect()) as conn:
                while not self.stop_event.wait(self.interval):
                    self.run_state.update(conn)
                self.run_state.update(conn)
        except BaseException as e:
            self.error=type(e).__name__+": "+str(e)[:200]
            setter=getattr(self.run_state,"set_fatal",None)
            if setter: setter("progress monitor failure: "+self.error)
            self.stop_event.set()

    def stop(self, timeout=5.0):
        self.stop_event.set()
        if self.thread: self.thread.join(timeout)
        if self.thread and self.thread.is_alive():
            setter=getattr(self.run_state,"set_fatal",None)
            if setter: setter("progress monitor did not stop within timeout")
            return False
        return True
