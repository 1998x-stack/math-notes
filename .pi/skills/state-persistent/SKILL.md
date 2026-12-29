---
name: state-persistent
description: Keep a math-notes Pi session working across settlement boundaries until every outstanding repair-queue topic is reconciled, verified and recorded. Use when /persistent is on, when a state-persistent reconciliation prompt arrives, or when deciding what to do with blocked/partial/needs-review topics.
---

# state-persistent · reconciliation rules

The extension `.pi/extensions/state-persistent.ts` continues the **same session** from a single
authoritative hook (`agent_before_settle`). It never starts new work on its own; it re-reads the
task inventory and hands back one reconciliation prompt while actionable work remains.

## Authoritative state

| Layer | Path | Role |
|---|---|---|
| Task queue (source of truth) | `~/.local/share/math-notes-repair/queue.db` (`tools/repair_queue.py`) | topic ids, states, rounds, reason, commit sha, ledger |
| Snapshot validated by the extension | `.state/manifest.json`, `.state/task-<ID>.json` | expected inventory, digest, outstanding/actionable/external lists |
| Bridge CLI | `tools/persistent_state.py` | `snapshot`, `status --json`, `complete`, `blocker`, `reopen` |
| Control | `.state/control.json` | `enabled` (default false) |
| Config | `.state/config.json` (optional) | `max_continuations` (12), `stale_limit` (2), `max_wall_ms`, `prompt_topics` |
| Lifecycle log | `.state/lifecycle.jsonl` | one JSON line per boundary decision |

Use the venv interpreter: `~/.local/share/math-notes-repair/venv/bin/python tools/persistent_state.py …`

Status mapping (queue → extension): `committed`→`completed`, `unchanged`→`verified_no_change`,
`partial`→`needs-review`, `blocked`→`blocked`, `error`→`failed`, `claimed/ready/editing/checking/exporting/publishing`→`in_progress`.
Only `completed` and `verified_no_change` are terminal.

## Reconciliation procedure (one topic at a time)

1. **Read the record, not the label.** `cat .state/task-<ID>.json` plus the queue reason
   (`status --json` → `tool repair_queue.py`/`pi_repair.py status`), `review.md` in each variant,
   and `content.json` / `note.html` / `png/manifest.json` of the topic.
2. **Diagnose.** Is it truly unfinished, a stale label (state out of date with the repository),
   a math/editorial defect, a reading-edition drift (`build(content.json) != note.html`), a
   renderer/layout capacity limit, or a genuine human-arbitration item?
3. **Fix only what is authorized.**
   - Bilingual content edits in `notes/<stage>/<track>/<unit>/<ID>/{zh-CN,en}/{xiaohongshu,douyin,wechat}/content.json`
     (same cards, same numbers/operators/MathML in both languages, `block.text` ≤ 180 chars,
     English cards are the tightest — measure, do not guess).
   - Reading-only figures become `.json` gallery evidence (`illustrations.json`), never deleted art.
   - `publication.json` stays `reviewing`; visual review stays `NOT_RUN`. Never fabricate evidence.
4. **Verify before recording.** `$PY tools/reexport_topic.py <ID>` then
   `$PY tools/verify_repair_topic.py <ID>` must print `"ok": true` (project-local: rebuild from
   content.json + measure + parity + PNG manifest; `--allow-noop` accepts a clean working tree,
   `--allow-catalog-paths` additionally tolerates `data/topics/**` + `data/views/**` for catalog
   metadata fixes only). Both need the venv interpreter (`playwright`). Then append the
   `## Pi 双语修订记录 · <ID> · <slot>` block to each variant's `review.md`.
5. **Commit (local only).** `git add <topic dir> && git commit -m "notes(<ID>): …"` — one focused
   commit per topic. Never `git push`, never rewrite history, never touch `data/topics/**`, `_site`.
6. **Record evidence.**
   - Resolved: `python tools/persistent_state.py complete <ID> --commit <sha> --reason "<what changed + how verified>"`
   - Genuine external blocker (renderer change needing user authorization, human arbitration):
     `python tools/persistent_state.py blocker <ID> --cause "<precise cause>" --action "<who must do what>"`
   - Wrongly labelled: `python tools/persistent_state.py reopen <ID> --reason "…"`
7. **Never** re-verify and re-commit a `completed` topic; never mark `completed` without a commit
   sha and verification evidence; never widen scope to make a number drop.

## Loop guarantees

- **Continuation**: `agent_before_settle` returns one `custom_message` + `continue: true` while
  `actionable > 0`. `completed`/`verified_no_change` topics do not count as actionable.
- **Stop**: when `actionable == 0` (all remaining are recorded external blockers), the extension
  settles, disables itself and reports the external blockers. External blockers are reported, never
  claimed as fixed.
- **No-progress protection**: the queue `digest` is compared across continuations; the loop
  stops before issuing the `stale_limit`-th unchanged continuation (with `stale_limit: 2`, one
  unchanged continuation is allowed, the second consecutive unchanged digest settles).
- **Budget**: `max_continuations` (default 12) and `max_wall_ms` per session; `/persistent resume`
  resets the budget after an intentional stop.
- **Abort**: an aborted run skips `agent_before_settle`; `agent_settled{aborted:true}` disables the
  extension so an explicit user abort is never overridden.
- **Invalid state** (missing manifest, unreadable/corrupt/empty queue, digest mismatch, missing
  task record): the loop refuses to continue **and** never reports completion.

## Commands

```
/persistent on | off | status | resume
```

`status` prints inventory counts, continuation budget, session id and any recorded external blockers.
