# P0 production reliability and pedagogy rollout — 2026-12-08

Baseline: main `65bed43d5a613db20cf59caa987db59aa97de626`. Pages auto deployment stays paused; no local queue/state is modified by GitHub PRs. #48 integrated the complete production branch history. Full production PR CI passed; that is not human editorial approval.

## Phase 1 — isolated candidate in this PR

| Workstream | Implementation | Boundary |
| --- | --- | --- |
| A branch migration | Read-only preflight under existing stopped-controller lock; exact local source and main SHA, ancestry, clean index/worktree, no pending transactions, active rows or mismatched completed inventories | No binding write, backup/restore or activation yet |
| B recovery transaction | Incompatible fingerprint refresh retains original work, refuses existing target; metadata receipt before SQLite update | Covers the destructive sync window only; same-fingerprint explicit restart and cross-resource journal still require a dedicated transaction |
| C BLOCKED triage | Read-only legacy prefix routing for five historical categories, missing/mismatched seal, unknown; sanitized evidence, global auth indicator | No automatic retries, seal fabrication, adoption or real queue mutation |
| D semantic parity | Explicit paired numerical comparisons, percent direction, numeric bounds, simple length units and MathML mtext unit conflicts | Unsupported grammar, quantifiers, area/volume units and symbolic claims require independent math review |
| E diagnostic convergence | Fail closed on communication non-PASS without evidence; stable code for typed schema/fallback/semantic issues; severity count from diagnostic or review | Legacy prose layout errors still lack stable DOM element identities; no new quality approval |
| Pedagogy | Acceptance plan below | No notes changed in this PR |

Run targeted P0 workflow and original full CI. Do not merge with failing tests. Changes to scripts/*.py alter the existing aggregate fingerprint. Stop local production before updating; inspect exhausted checkpoints before any sync. Do not manually edit git-branch.json.

## Phase 2 — migration and recovery transaction

1. In a temporary Git repository and SQLite fixture, implement explicit migration plan with source/target SHA, existing binding, exact completed-seal/HEAD bytes, all pending receipts, queue snapshot and target asset conflicts. Require owner-approved plan hash for apply. Resolve dirty/active/changed assets on original branch. Back up SQLite via backup API, archive original binding and immutable evidence before mutation; do not rewrite checkpoints or manufacture seals.
2. Persist migration intent, atomically replace only binding, record completion, and replay exact before/after values after crash. Refuse changes to Git ref, queue snapshot or conflicting intent; provide verified rollback when safe. Cover non-ancestor, stale SHA, mismatched seal, pending Git journal, competing process and interrupted write tests. Only then offer a real migration command.
3. Extend recovery journal for explicit restart and archive/row transitions; persist intent before moving any work, preserve old seal/attempts/runtime; test before/after filesystem operation, SQLite commit and receipt creation. No implicit reset of repair budget.
4. Extend triage to inspect actual checkpoints, original ready/slot inventory and authoritative local controller state. Produce eligibility reasons, not commands that mutate state. Use existing recover-seal/adopt-existing/revise paths, never a parallel adoption system.

## Phase 3 — mathematical parity and convergence

Add typed semantic claims with source spans, direction, units including area/volume, quantified conditions, interval endpoints, equations versus identities, and supported symbolic assertions. Differential tests include genuine translations, negated expressions, reordered roles and counterexamples. Audit historical candidates in report-only mode before expanding blocking rules. Preserve schema, independent bilingual math and browser gates. Add typed stable layout issue codes tied to card/element identity, measurements and structural split lineage; do not collapse distinct issues. Track repair regressions, candidate content coverage and measured improvements; deterministic checks cannot certify pedagogy or mathematical correctness. Reuse formula registry and Skill symbolic engine.

## Phase 4 — separate pedagogy revision PR

Use current main assets, not superseded generators from #45/#46. Baseline-check topic bytes before editing. Each topic is a six-version transaction (Chinese/English × three platforms). Preserve pinned curriculum source and distinguish original editorial content from textbook evidence.

| Topic | Acceptance requirements |
| --- | --- |
| PRI-G03-S2-C04-001 | Explicit different-whole counterexample with equal unit fraction amount; three-step recap; denominator condition and whole-number grouping limitation |
| PRI-G03-S2-C06-002 | 3×3 unit square counting before rectangle-area formula; same-sized squares; no gaps/overlaps; actual scale disclaimer |
| PRI-G03-S2-C06-003 | Positive same-unit lengths; consistent factor order, full dimensioned equations where layout permits; rectangle/square symbolic recap |
| PRI-G03-S2-C06-004 | Independent direction/factor/adjacent-vs-cross-level recap; preserve reverse practice, same physical area and two-step conversion |

For each topic: read both canonical decks and all six manifests; validate candidate schema, bilingual structure and explicit semantic claims, independent math review, layout and real six-edition browser exports; check PNG decode, hashes, order, body parity, content source, before/after audit; commit one topic only after its complete gates. Keep review/published fields honest; no false human visual or independent review approval. Do not directly overwrite local sealed assets; use revision workflow for local queue reconciliation. Rollback via versioned commit, not deletion of history.

## Merge gates

Focused tests and full CI success, diff reviewed against exact main, no unrelated asset or policy changes. Prior CI success is not proof of this PR. Any local migration remains opt-in and separately evidenced. Pages size protection remains unchanged.

## Phase 2 implementation update

The PR now includes explicit plan-hash migration apply, a SQLite backup with quick_check and logical row hash, committed Git blob byte verification, binding intent/receipt replay, and pending migration guards. Explicit restart now uses the existing recovery journal, exact archived work inventory, and before/after queue comparison. Sealed work refuses destructive restart and fingerprint refresh. Migration backup is local-only; automatic rollback is not implemented. No actual owner queue migration has occurred. Tests include synthetic interrupted binding writes, SQLite update failure after work rename, and a temporary real Git repo. Current CI must be rechecked for the exact final head.
