# Delayed Codex delegation harness (registered 2026-12-26)

> **Retired 2026-12-29.** The harness scripts, its durable state and the launchd plist were
> archived at `~/.local/share/math-notes-repair/archive/2026-12-29/{codex-harness,launchd}/`.
> Commands and paths below are historical (nothing is installed or loaded any more).

Scheduler/harness — **not** part of the note pipeline. It waits 10.5 h and then runs Codex CLI
unattended with full access on this repository.

| Item | Value |
| --- | --- |
| Registered | 2026-12-26 21:05:23 CST (`1798290323`) |
| Scheduled launch | **2026-12-27 07:35:23 CST** (`1798328123`, `2026-12-26T23:35:23Z`) |
| Model / effort | `gpt-6.3-astra`, reasoning effort `persistent` (from `~/.codex/config.toml`, `codex doctor`: auth `chatgpt`) |
| Harness source | `/tmp/math-notes-codex/` (durable mirror `~/.local/share/math-notes-codex/harness/`, which launchd runs) |
| State / ledger / logs | `~/.local/share/math-notes-codex/{state.d,checkpoints.jsonl,logs/}` |
| launchd agent | `~/Library/LaunchAgents/com.1998x.math-notes-codex.plist` (`RunAtLoad`, `StartInterval 300`, calendar backstop) |
| Running supervisor | screen session `math-notes-codex` (TCC-capable; see below) |

## Why there are two launchers

macOS TCC denies a launchd agent access to `~/Desktop` (`ls: Operation not permitted`), and
`launchctl bsexec`/`asuser` from a launchd job cannot import a terminal's permission. So:

- `agent.sh` starts the supervisor inside a `screen` session created from a terminal — it inherits the
  terminal's privacy permission and can read the repository. This is the live runner now.
- The launchd agent runs `launcher.sh` every 5 minutes: it starts a supervisor only when none is alive
  (`shlock` on `run.lock` plus a command-line check of the holder). In a launchd context the supervisor
  logs `tcc-denied`, notifies once, burns **no** attempt and waits up to 60 minutes for access.
- For fully unattended recovery after a reboot, grant Full Disk Access to `/bin/bash`
  (System Settings → Privacy & Security → Full Disk Access); until then `agent.sh` must be run once from
  a terminal after a reboot.

## Commands

```bash
/tmp/math-notes-codex/status.sh                       # target, remaining, phase, attempts, launchd, ledger tail
/tmp/math-notes-codex/selftest.sh                     # 48 stub-Codex assertions (never calls real Codex)
/tmp/math-notes-codex/agent.sh                        # start the TCC-capable supervisor (screen)
/tmp/math-notes-codex/cancel.sh                       # cancel + unload launchd (state/logs kept)
/tmp/math-notes-codex/resume.sh                       # resume (MN_CODEX_RESET_ATTEMPTS=1 for a fresh budget)
MN_CODEX_FORCE=1 /tmp/math-notes-codex/register.sh    # re-arm with a fresh 10.5 h delay
tail -f ~/.local/share/math-notes-codex/logs/supervisor.log ~/.local/share/math-notes-codex/checkpoints.jsonl
```

## Behaviour

- Before target: wait in 30 s ticks with a heartbeat; nothing is launched.
- At target: `codex exec --model gpt-6.3-astra --effort persistent --dangerously-bypass-approvals-and-sandbox
  --color never --json -o … - < prompt.md`, cwd = repo; retries use `codex exec resume <thread_id>`.
- Missed window (sleep/reboot/offline): launches once when available and records `late_seconds`.
- Bounded attempts (6) with backoff 60 s × n (cap 900 s), 6 h per-attempt runtime cap, 45 min silence
  watchdog with CPU-progress and sleep detection; `phase=blocked` is terminal and notifies.
- Waits for the `pi_repair` campaign locks to clear (up to 90 min) before editing tooling.
- Only local commits; the prompt forbids `git push`, destructive git commands, mass generation and
  export regeneration.
