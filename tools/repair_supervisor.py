"""Background supervisor for the repair controller.

One supervisor per state directory. It drains the durable queue, restarts the controller
after a crashed run with bounded exponential backoff, and refuses to enter a restart storm.
It never runs `git push` and never touches the remote.
"""
import fcntl
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
STATE = Path.home() / ".local/share/math-notes-repair"
LOG = STATE / "supervisor.log"
LOCK = STATE / "supervisor.lock"
STOP = STATE / "STOP"
CONTROLLER = [sys.executable, str(ROOT / "tools/pi_repair.py"), "run", "--all-existing"]
MAX_RESTARTS = 5
WINDOW = 600
STALL_SECONDS = 1200
BASE_DELAY = 15
CAP_DELAY = 300
LOG_LIMIT = 1_000_000


def note(kind, **fields):
    entry = dict(ts=int(time.time()), kind=kind, **fields)
    with LOG.open("a", encoding="utf-8") as log:
        log.write(json.dumps(entry, ensure_ascii=False) + "\n")
    print(time.strftime("%F %T"), kind, json.dumps(fields, ensure_ascii=False), flush=True)


def rotate():
    if LOG.exists() and LOG.stat().st_size > LOG_LIMIT:
        LOG.replace(LOG.with_suffix(".log.1"))


def children():
    """Report stray controller processes so an operator can see orphans explicitly."""
    out = subprocess.run(["pgrep", "-fl", "tools/pi_repair.py run"], text=True, capture_output=True)
    return [line for line in out.stdout.splitlines() if line.strip()]


def main():
    STOP.unlink(missing_ok=True) if "--clear-stop" in sys.argv else None
    STATE.mkdir(parents=True, exist_ok=True)
    rotate()
    lock = LOCK.open("a")
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        note("duplicate-supervisor", pid=os.getpid())
        raise SystemExit(2)
    signal.signal(signal.SIGTERM, lambda *_: (_ for _ in ()).throw(SystemExit(0)))
    restarts = []
    note("supervisor-start", pid=os.getpid(), head=_head())
    delay = BASE_DELAY
    while not STOP.exists():
        strays = children()
        started = int(time.time())
        with (STATE / "production.log").open("a", encoding="utf-8") as log:
            process = subprocess.Popen(CONTROLLER, cwd=str(ROOT), stdout=log, stderr=subprocess.STDOUT)
            quiet_since, mark = time.time(), _progress_size()
            while process.poll() is None:
                time.sleep(30)
                current = _progress_size()
                if current != mark:
                    mark, quiet_since = current, time.time()
                elif time.time() - quiet_since > STALL_SECONDS:
                    note("stalled-controller", silent=int(time.time() - quiet_since), pid=process.pid)
                    process.terminate()
                    try:
                        process.wait(30)
                    except subprocess.TimeoutExpired:
                        process.kill()
                    break
            code = process.wait()
        duration = int(time.time()) - started
        if STOP.exists():
            note("stopped", code=code, seconds=duration)
            break
        if code == 0:
            note("drained", code=0, seconds=duration)
            break
        restarts = [ts for ts in restarts if int(time.time()) - ts < WINDOW] + [int(time.time())]
        note("controller-exit", code=code, seconds=duration, restarts=len(restarts),
             strays=len(strays))
        if len(restarts) > MAX_RESTARTS:
            note("restart-storm", restarts=len(restarts), window=WINDOW,
                 action="supervisor stops; inspect production.log and errors.jsonl, then resume")
            raise SystemExit(3)
        while delay > 0 and not STOP.exists():
            time.sleep(1)
            delay -= 1
        delay = min(CAP_DELAY, delay * 2)
    note("supervisor-end", pid=os.getpid())


def _progress_size():
    log = STATE / "production.log"
    return log.stat().st_size if log.exists() else 0


def _head():
    try:
        return subprocess.run(["git", "rev-parse", "HEAD"], cwd=str(ROOT), text=True,
                              capture_output=True, check=True).stdout.strip()
    except Exception:
        return ""


if __name__ == "__main__":
    main()
