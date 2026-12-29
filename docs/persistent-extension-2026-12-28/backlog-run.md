# Real math-notes backlog run · state-persistent extension

Run date 2026-12-28, `iagent/standard` only, one Pi session, `--print --mode json -a` in the
repository (project-local `.pi/extensions/state-persistent.ts`), budget from `.state/config.json`:
`max_continuations 6`, `stale_limit 2`, `prompt_topics 4`.

## Before / after inventory (authoritative repair queue, 1071 topics)

| Status | Before | After |
|---|---|---|
| `completed` (queue `committed`) | 724 | 731 |
| `verified_no_change` (queue `unchanged`) | 190 | 190 |
| `blocked` | 107 | 102 |
| `needs-review` (queue `partial`) | 50 | 48 |
| **actionable outstanding** | **157** | **150** |
| external blockers recorded | 0 | 0 |

Evidence: `.state/manifest.json` at commit `089c5439be` (before) and the committed snapshot after
the run; `tools/persistent_state.py status --json` recomputes the same counts from `queue.db`.

## Loop behaviour in the real session

Session `01a2bc6f-0626-7745-baf3-5fccad7fde88` (lifecycle log: `backlog-run-lifecycle.jsonl`):

| Event | Detail |
|---|---|
| `session-start` | actionable 157, enabled true, state ok |
| 7 agent runs | `agent_start` ×7, `agent_end` ×7, **98 `turn_start` model requests**, 1 `agent_settled` |
| 6 automatic continuations | `continue n=1..6`, digest changed every time (stale stayed 0 — real progress each run) |
| settle | `reason budget-exhausted`, `continuations 6`, control auto-disabled, process exit 0 |

## Per-topic records (all verified with `tools/verify_repair_topic.py <ID> --allow-noop` → `ok: true`)

| Topic | Queue state | Commit | What was done |
|---|---|---|---|
| ALE-P1-C01-01 | completed | `42fa9468d6` | Practice duplicated the worked example (2x²−10x+12 → x=2,3); replaced with 2x²−18x+40 = 2(x−4)(x−5), roots 4, 5, substitutions 32−72+40=0 and 50−90+40=0 |
| ALE-P1-C07-02 | completed | `641f4e7dc2` | Domain wording fixed; reading-edition prose absorbed into `content.json`; reading-only figure kept in `illustrations.json` |
| ALE-P2-C03-04 | completed | `08bf13217e` | Reading prose absorbed and layout drift removed |
| ALE-P3-C01-05 | completed (stale label) | `e9a7cc0abb` | Repository already satisfied the concern; verification evidence recorded in six `review.md` files |
| ALE-P3-C06-01 | completed (stale label) | `f3a0e96ab9` | Same: stale label, verification recorded |
| ALE-P3-C08-01 | completed | `34f26f52f6` | Separation-of-variables domain condition restored (`g(y)≠0` and original equation defined); constant solution / initial-value check reworded |
| ALE-P3-C09-06 | completed | `c6a8474ec7` | Existence/uniqueness of complex square roots: fundamental theorem of algebra gives a root w; u²=w² ⇒ (u−w)(u+w)=0 ⇒ u=±w; w≠0 ⇒ two distinct roots; z=0 ⇒ only w=0 |

All seven topics: six exports rebuilt, `build(content.json) == note.html`, bilingual parity and
`check_variants` pass, PNG manifests match, `publication.json` unchanged (`reviewing`), visual
review `NOT_RUN`.

## Phase 2 — resumed until no actionable topic was left (same session)

After the first budget-bounded batch the loop was resumed 21 times with `/persistent resume`
inside the same session `01a2bc6f-0626-7745-baf3-5fccad7fde88` (2026-12-28T12:41Z → 23:36Z):

| Metric | Value |
|---|---|
| `/persistent resume` rounds | 21 |
| automatic continuations | 127 (`continue` events, one unchanged-digest/stale continuation) |
| settle events | 22 `budget-exhausted` (max_continuations 6) + 1 final `no-actionable-tasks` |
| topics completed in phase 2 | 149 (151 `notes(...)` commits, 149 distinct topics; 2 topics have a follow-up evidence commit) |
| external blockers recorded | 1 (`SUP-PRI-066`) |
| actionable outstanding | 150 → **0** |

Final inventory: `completed 880 · verified_no_change 190 · blocked 1 (external) · needs-review 0`
= 1071 topics. All 6 426 `publication.json` files remain `reviewing`.

Independent sweep over the 149 phase-2 topics (no browser): `build(content.json) == note.html`,
`communication.review` pass, PNG manifest card count, bilingual `parity`, `check_variants`,
`publication.json == reviewing` → 0 problems; 5 topics spot-checked with
`tools/verify_repair_topic.py --allow-noop` (Chromium DOM/probe/PNG) → all `ok: true`.
Only `.state/` changed outside `notes/**`; `data/topics/**` and `.pi/skills/math-note-design/**`
untouched by the loop.

### Remaining external blocker

`SUP-PRI-066` — the six note variants are already correct (缺顶面/缺上盖, `verify_repair_topic`
passes) but `data/topics/primary/supplement.jsonl` still describes the open cuboid as
"缺一个底面". Fixing that is catalog metadata outside the topic directory and outside the
repair authorization, so it is recorded as an external blocker with the required action:
edit the JSONL description to "无盖长方体缺一个顶面…", then `catalog.py --write-views`.

### Bookkeeping note

The legacy `variants` table in `queue.db` was not kept in sync for older rows (145 topics have
`topics.state='committed'/'unchanged'` with `variants.state='pending'`; 45 unchanged topics show
`variants.state='committed'`). Statistics and the extension read `topics.state` only, so this
is cosmetic; a one-off `UPDATE variants SET state = (SELECT state FROM topics ...)` would align it.

## Resume / rollback

```
/persistent resume        # in Pi: continues while actionable > 0
/persistent status        # counts, budget, session
```
Rollback and file list: `README.md` in this folder.
