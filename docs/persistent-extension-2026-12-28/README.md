# state-persistent · project-local persistent execution for math-notes

A minimal, project-local Pi extension that keeps **one** Pi session working until the
outstanding math-notes repair-queue topics are reconciled, verified and recorded, without
repeated manual "continue" prompts. It is disabled by default and adds no external supervisor,
database or provider configuration.

## Files

| Path | Purpose |
|---|---|
| `.pi/extensions/state-persistent.ts` | the extension (single continuation hook: `agent_before_settle`) |
| `.pi/skills/state-persistent/SKILL.md` | companion skill: reconciliation / checkpoint / completion rules |
| `tools/persistent_state.py` | bridge CLI between the authoritative repair queue and `.state/` |
| `.state/manifest.json` | validated task inventory snapshot (expected count, digest, counts, outstanding/actionable/external lists) |
| `.state/task-<ID>.json` | one record per outstanding topic (status, tier, queue reason, optional external blocker) |
| `.state/config.json` | optional budget/config overrides (not committed) |
| `.state/control.json` | `enabled` toggle written by `/persistent on|off` (local, ignored) |
| `.state/lifecycle.jsonl` | one JSON line per boundary decision (local, ignored) |
| `tests/test_persistent_state.py` | 13 Python tests for the bridge CLI |
| `tests/state_persistent_extension.test.mjs` (+ `tests/test_state_persistent_extension.py`) | 13 Node tests for the extension logic |

## Usage

```
/persistent on      # enable for this repository (persisted in .state/control.json)
/persistent status  # inventory counts, continuation budget, session id, external blockers
/persistent off     # disable
/persistent resume  # re-enable, restart the budget, and start the reconciliation prompt now
```

Options are read from `.state/config.json` (all optional):
`max_continuations` (12), `stale_limit` (2), `max_wall_ms` (8h), `prompt_topics` (8),
`tool_timeout_ms` (30 s), `tool` (`tools/persistent_state.py`).

Authoritative state stays the repair queue (`~/.local/share/math-notes-repair/queue.db`,
`tools/repair_queue.py`). The extension only reads the bridge CLI:

```
python tools/persistent_state.py snapshot          # materialise .state/ from the live queue
python tools/persistent_state.py status --json     # validate snapshot vs live queue
python tools/persistent_state.py complete <ID> --commit <sha> --reason "<evidence>"
python tools/persistent_state.py blocker  <ID> --cause "<cause>" --action "<required action>"
python tools/persistent_state.py reopen   <ID> --reason "<why the label was wrong>"
```

Status mapping: `committed`→`completed`, `unchanged`→`verified_no_change`,
`partial`→`needs-review`, `blocked`→`blocked`, `error`→`failed`, `claimed/ready/…`→`in_progress`.
Only `completed` and `verified_no_change` are terminal; a `blocked` task with an `external`
blocker and a concrete required action is **reported** rather than counted as actionable.

## Execution loop

```
agent run → agent_before_settle → read + validate .state (vs live queue)
      actionable > 0 → append one custom_message (reconciliation prompt) + continue: true
      actionable = 0 → settle, auto-disable, report counts + external blockers
```

Safety guards in the same single hook: budget (`max_continuations`, `max_wall_ms`),
no-progress (`digest` unchanged `stale_limit` times), duplicate-continuation suppression
(one continuation per run, re-armed on `agent_start`), session switch reset, invalid state
fail-closed (missing/corrupt manifest, empty queue, digest mismatch, missing task record),
abort respected (`aborted` runs skip the hook; `agent_settled{aborted:true}` disables the
extension).

## Validation

```
~/.local/share/math-notes-repair/venv/bin/python -m unittest \
    tests.test_persistent_state tests.test_state_persistent_extension tests.test_topic_tools \
    tests.test_gitignore_contract
node --test tests/state_persistent_extension.test.mjs
```

Isolated suites: 15 Python bridge tests + 14 Node extension tests, plus the 3-test wrapper
(`tests.test_state_persistent_extension`, which also feeds the bridge's real `status --json`
through the TS `parseStatus`), 4 tool tests (`tests.test_topic_tools`) and 5 gitignore-contract
tests — 27 Python tests in the command above, all passing.

Real `iagent/standard` integration evidence (see `continuation-*.json*` and `abort-summary.json`):

| Test | Result |
|---|---|
| continuation (4 topics, one completed per run, scratch workspace | session `01a2bc58-85fd-719c-b4a1-fd6c3548ea9f`, **3 automatic continuations** in the same session, 4 `agent_start` runs / 9 `turn_start` model requests, 1 `agent_settled`, settle reason `no-actionable-tasks`, control auto-disabled, exit 0 |
| abort (RPC mode, abort sent during the 2nd agent run) | `agent_start` 2, `agent_settled{aborted:true}`, lifecycle `settled aborted:true`, control auto-disabled, remaining 2 tasks untouched |

## Limitations

- The extension continues an existing Pi **process**; it cannot reload itself into a session
  that was already running when the extension file was created (run `/reload` or start Pi after
  installing it).
- Continuation prompts are agent-authored (`custom_message`, `display: false`): they do not
  trigger human input hooks, slash commands, skills or prompt templates.
- The loop moves at the pace of the model; a topic that needs renderer/layout capability or
  human arbitration must be recorded as an external blocker instead of being forced complete.
- `.state/manifest.json` + task files are a snapshot: after any queue change run
  `tools/persistent_state.py snapshot`, otherwise the extension fails closed
  ("snapshot stale") as designed.

## Rollback

```
rm -rf .pi/extensions/state-persistent.ts .pi/skills/state-persistent \
       tools/persistent_state.py .state \
       tests/test_persistent_state.py tests/test_state_persistent_extension.py \
       tests/state_persistent_extension.test.mjs
# then revert the .gitignore guard lines (!*.ts, !*.mjs, !*.sh) and the trailing /.state/ block
# (tracked .state/manifest.json would remain unless removed from git as well)
```

No other repository file is touched: `data/topics/**`, `notes/**`, `publication.json`,
`.pi/skills/math-note-design/**` and `_site` are untouched by the extension and its tests.
