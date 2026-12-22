#!/bin/bash
# macOS, same login session. Do not leave model sessions attached to a terminal.
set -eu
umask 077
cd "$(dirname "$0")/.."
S="$HOME/.local/share/math-notes-repair"
P="$S/venv/bin/python"
export TMPDIR=/private/tmp
export GIT_TERMINAL_PROMPT=0
export PATH="/opt/homebrew/bin:/usr/local/bin:$PATH"
mkdir -p "$S"
case "${1:-status}" in
  start|resume)
    [ "$(git branch --show-current)" = main ] || { echo 'Expected main'; exit 1; }
    command -v pi >/dev/null
    test -x "$P"
    if screen -ls | grep -q '[.]math-notes-repair[[:space:]]'; then
      echo 'A repair session already exists'; exit 1
    fi
    if [ "$1" = resume ]; then rm -f "$S/STOP"; fi
    if [ -f "$S/STOP" ]; then echo 'STOP present; use resume'; exit 1; fi
    screen -dmS math-notes-repair /bin/bash -c '
      exec /usr/bin/nohup /usr/bin/caffeinate -is "$1" -u tools/pi_repair.py run --all-existing --push </dev/null >>"$2/production.log" 2>&1
    ' _ "$P" "$S"
    ;;
  stop) touch "$S/STOP" ;;
  monitor)
    screen -dmS math-notes-monitor /bin/bash -c '
      exec /usr/bin/nohup "$1" -u tools/repair_status.py </dev/null >>"$2/monitor.log" 2>&1
    ' _ "$P" "$S"
    ;;
  status)
    "$P" tools/pi_repair.py status
    screen -ls | grep '[.]math-notes-' || true
    ;;
  *) echo 'Usage: repair_background.sh start|stop|resume|status|monitor'; exit 2 ;;
esac
