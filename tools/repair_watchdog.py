"""Always-on watchdog for the repair pipeline.

Every few minutes it asks the controller how healthy the queue is and restarts the
supervisor when work is waiting but nothing is running (crash, reboot, logout).
It never starts a second pipeline, never pushes, and never edits notes.
"""
import fcntl
import json
import os
from pathlib import Path
import subprocess
import sys
import time

import pi_repair as repair

ROOT = Path(__file__).resolve().parents[1]
STATE = repair.STATE
LOG = STATE / "watchdog.log"
LOCK = STATE / "watchdog.lock"
INTERVAL = 300
RESTART_BUDGET = 4          # supervisor starts allowed per hour
WINDOW = 3600


def running(name):
    path = STATE / name
    if not path.exists():
        return False
    with path.open("a") as handle:
        try:
            fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            return True
        return False


def decide(report, supervisor, controller):
    """Pure decision: what should the watchdog do right now?"""
    if report.get("stop"):
        return "stopped"
    if not report.get("queued"):
        return "drained"
    if supervisor or controller:
        if report.get("healthy"):
            return "watch"
        return "alert"
    return "restart"


def note(kind, **fields):
    entry = dict(ts=int(time.time()), kind=kind, **fields)
    with LOG.open("a", encoding="utf-8") as log:
        log.write(json.dumps(entry, ensure_ascii=False) + "\n")


def restart():
    subprocess.run([sys.executable, str(ROOT / "tools/repair_supervisor.py")],
                   cwd=str(ROOT), stdin=subprocess.DEVNULL,
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)


def main():
    STATE.mkdir(parents=True, exist_ok=True)
    lock = LOCK.open("a")
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        note("duplicate-watchdog", pid=os.getpid())
        return
    note("watchdog-start", pid=os.getpid())
    restarts = []
    while True:
        try:
            report = repair.health()
            if (STATE / "STOP").exists():
                report["stop"] = True
            action = decide(report, running("supervisor.lock"), running("controller.lock"))
            if action == "restart":
                restarts = [ts for ts in restarts if int(time.time()) - ts < WINDOW] + [int(time.time())]
                if len(restarts) > RESTART_BUDGET:
                    note("restart-budget-exhausted", restarts=len(restarts), window=WINDOW)
                    return
                note("restart-supervisor", queued=report.get("queued"), campaign=report.get("campaign"),
                     restarts=len(restarts))
                restart()
            elif action == "alert":
                note("unhealthy", reasons=report.get("reasons"), leased=report.get("leased"))
            else:
                note("tick", action=action, queued=report.get("queued"), campaign=report.get("campaign"),
                     seconds_since_event=report.get("seconds_since_event"))
        except Exception as exc:                       # never let the watchdog die silently
            note("watchdog-error", error=f"{type(exc).__name__}: {exc}"[:200])
        time.sleep(INTERVAL)


if __name__ == "__main__":
    main()
