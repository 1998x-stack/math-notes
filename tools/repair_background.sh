#!/bin/bash
# macOS, same login session. Never leaves model sessions attached to a terminal.
# The pipeline only makes local commits; it never pushes to any remote.
set -eu
umask 077
cd "$(dirname "$0")/.."
S="$HOME/.local/share/math-notes-repair"
P="$S/venv/bin/python"
export TMPDIR=/private/tmp
export GIT_TERMINAL_PROMPT=0
export PATH="/opt/homebrew/bin:/usr/local/bin:$PATH"
mkdir -p "$S"

running() {
  "$P" - <<'PY'
import fcntl, os, sys
from pathlib import Path
state = Path(os.path.expanduser("~/.local/share/math-notes-repair"))
for name in ("supervisor.lock", "controller.lock", "watchdog.lock"):
    path = state / name
    if not path.exists():
        continue
    with path.open("a") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            sys.exit(0)
sys.exit(1)
PY
}

start() {
  [ "$(git branch --show-current)" = main ] || { echo 'Expected main'; exit 1; }
  command -v pi >/dev/null
  test -x "$P"
  if running; then echo 'A repair supervisor or controller is already running'; exit 1; fi
  if [ -f "$S/STOP" ]; then echo 'STOP present; use resume'; exit 1; fi
  screen -dmS math-notes-repair /bin/bash -c '
    exec /usr/bin/nohup /usr/bin/caffeinate -is "$1" -u tools/repair_supervisor.py </dev/null \
      >>"$2/supervisor.log" 2>&1
  ' _ "$P" "$S"
  echo "supervisor started; log: $S/supervisor.log"
}

case "${1:-status}" in
  start) start ;;
  resume)
    rm -f "$S/STOP"
    if running; then echo 'A repair supervisor or controller is already running'; exit 1; fi
    start
    ;;
  stop)
    touch "$S/STOP"
    echo "STOP set; the controller finishes the current topic, then exits"
    ;;
  monitor)
    if screen -ls | grep -q '[.]math-notes-monitor[[:space:]]'; then
      echo 'Monitor already running'; exit 0
    fi
    screen -dmS math-notes-monitor /bin/bash -c '
      exec /usr/bin/nohup "$1" -u tools/repair_status.py </dev/null >>"$2/monitor.log" 2>&1
    ' _ "$P" "$S"
    echo 'dashboard http://127.0.0.1:8001/'
    ;;
  watch)
    if screen -ls | grep -q '[.]math-notes-watchdog[[:space:]]'; then
      echo 'Watchdog already running'; exit 0
    fi
    screen -dmS math-notes-watchdog /bin/bash -c '
      exec /usr/bin/nohup "$1" -u tools/repair_watchdog.py </dev/null >>"$2/watchdog.out" 2>&1
    ' _ "$P" "$S"
    echo "watchdog started; log: $S/watchdog.log"
    ;;
  health)
    "$P" tools/pi_repair.py health
    ;;
  status)
    "$P" tools/pi_repair.py status
    screen -ls | grep '[.]math-notes-' || true
    ;;
  *) echo 'Usage: repair_background.sh start|resume|stop|status|monitor|watch|health'; exit 2 ;;
esac
