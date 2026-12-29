# Workspace hygiene · 2026-12-29

Cleanup pass after the persistent backlog run finished (all 1 071 topics resolved).
Vocabulary used here: **working-tree dirt** (untracked, must be 0) · **derived artifacts**
(rebuildable: `_site/`, `_p0_audit/`, `browser-artifacts/`, `__pycache__/`, `scripts/state/`,
`scripts/.venv/`) · **runtime state store** (non-rebuildable: repair `queue.db`, `progress/`,
`.state/manifest.json`) · **scratch / ephemeral** (per-topic candidate dirs, pilots, parity
snapshots, `/tmp` scripts) · **orphan daemons** · **evidence artifacts**.

## Removed (rebuildable or ephemeral)

| Path | Size | Rebuild / note |
|---|---|---|
| `_site/` | 9.5 G | `python tools/build_site.py` (CI builds before `tests/test_site.py`, `test_quality.py`) |
| `scripts/.venv/` | 270 M | `python -m venv scripts/.venv && scripts/.venv/bin/pip install -r scripts/requirements.txt`; current gate interpreter is `~/.local/share/math-notes-repair/venv/bin/python` |
| `scripts/state/` | 43 M | legacy video/production pipeline runtime (Dec 3–4); recreated by that pipeline |
| `_p0_audit/`, `browser-artifacts/`, `__pycache__/`, `.DS_Store` | ~4 M | `python tools/p0_audit.py --output _p0_audit`; browser smoke tests; Python |
| `~/.local/share/math-notes-repair/`: 49 `TOPIC-<rand>/` candidate dirs, `pilot*`, `parity/` | 405 M | recreated by `pi_repair` runs |
| `/tmp` scratch: `sp-integration`, `sp-evidence`, `persistent-run`, harness/brief copies | 14 M | durable copies live in `tools/`, `docs/persistent-extension-2026-12-28/` |

Also stopped 3 detached `screen` sessions (watchdog, monitor, web — idle leftovers; restart with
`tools/repair_background.sh`) and unloaded the two stale launchd agents
`local.math-notes.monitor-10min` (failing every 10 min on a 0-byte sqlite) and
`com.1998x.math-notes-codex` (cancelled experiment).

## Archived (recoverable) → `~/.local/share/math-notes-repair/archive/2026-12-29/`

- `launchd/`: the two plists above
- `codex-harness/{state,scripts}`: `~/.local/share/math-notes-codex/` + `/tmp/math-notes-codex/`
- `queue.bak-variants-sync-1798519031`: pre-sync backup of the repair queue

## Kept on purpose

- `.state/` (tracked `manifest.json` + ignored `control.json`, `config.json`, `lifecycle.jsonl`)
- `~/.local/share/math-notes-repair/`: `queue.db`, `progress/` (1 071 records), `evidence/` (530 M
  before/after screenshots referenced by `docs/repair-pipeline-2026-12-25.md`), logs, `venv/` (229 M)
- `~/.pi/agent/sessions/` (Pi session history — user data), `~/Library/Caches/ms-playwright` (test browser)
- `.superpowers/` (plugin scratch; now pinned in `.gitignore`)

## `.gitignore` changes

- corrected the guard-block comments (the block is followed only by the narrow `.state`
  runtime ignores, which must be last to win over `!*.json` / `!*.jsonl`)
- added `/.superpowers/` (previously ignored only by a self-ignoring untracked file)
- trimmed `scripts/.gitignore` to `state/` + `local.json` (the only rules the root guard needs
  locally; the rest duplicated root patterns)
- `scripts/state/` and `scripts/.venv/` stay ignored via `scripts/.gitignore` and `.venv/`

`tests/test_gitignore_contract.py` passes (5 tests); working tree dirt stays 0.
