# Rule-change backlog (freeze active)

Freeze declared by monitor at 2027-01-01 19:45 GMT+8. Until `checkpoint.json`
reports `verified >= 30` and three consecutive batches show no wholesale
invalidation:

- Do not edit files under `tools/`, `tests/`, `.pi/skills/math-note-design`,
  `.pi/skills/math-note-repair`, `schemas/`, `scripts/*.py`, `data/taxonomy.json`,
  `data/research/p0-2026-12-03`, or the `.claude/skills/**` mirror. The rules
  digest covers these paths.
- Record new systemic defects here and in the gotchas index. Only topic content
  and durable evidence documents may change.
- Break the freeze only for a total deadlock in which no topic can pass; record
  the reason and affected stale receipt count in this file.

## BD-001 · Publication title metadata cannot be repaired through the candidate interface

- **Observed:** 2027-01-01 19:32 GMT+8, `PRI-G01-S1-C01-001` operation
  `2f7c1413af65458f92916d735a472b9f`. Audit returned `outcome: repair` with
  `changes: {"en.title": "Count them"}`, intending to update
  `publication.json` title (`Count Them`) to the already sentence-case deck title
  (`Count them`). The evaluated deck title was already `Count them`, so
  `pi_repair.apply_changes` correctly raised `ValueError: no effective edits` and
  the topic blocked with `retry: 0`.
- **Cause:** `publication.json` is intentionally immutable during topic repair
  (`transaction.editable` excludes it and `verify_repair_topic` rejects any
  publication change). The audit prompt does not tell the auditor that
  publication metadata is read-only, so it expressed a publication-metadata fix
  as an `en.title` deck-level change, producing a no-op repair rather than a
  clean/limitation outcome.
- **Invariant:** Every `repair` outcome must map to at least one effective change
  within the editable candidate paths; audit findings outside editable paths must
  be returned as limitations or unresolved shared/controller issues, not as
  no-op changes.
- **Repro:**
  ```sh
  python - <<'PY'
  import json, glob
  base = glob.glob('notes/primary/g01/*/PRI-G01-S1-C01-001')[0]
  deck = json.load(open(base + '/en/xiaohongshu/content.json'))
  pub = json.load(open(base + '/en/xiaohongshu/publication.json'))
  print(deck['title'], '|', pub['title'])
  PY
  ```
  Observed `Count them | Count Them`. The latest operation's `AUDIT` event has
  `changes` with the same value already in `content.json`.
- **Proposed post-freeze change:** Add to `AUDIT` prompt: `publication.json` is
  read-only; do not request publication metadata edits; report a publication/deck
  metadata casing mismatch in `limitations` unless it is a visible candidate
  defect. Optionally ignore no-op change keys as validation error with retry
  guidance. Re-audit affected topics after change.
- **Estimated affected topics:** at freeze time 2 topics / 6 slots already differed
  (`PRI-G01-S1-C01-001` `Count Them` vs `Count them`; `PRI-G01-S1-C01-004`
  `More or Less?` vs `More or less?`). During the freeze batch, audits also
  changed sentence-case `en.title` on `PRI-G02-S1-C02-001` (`Introduction to
  multiplication`), `PRI-G02-S1-C02-002` (`2–6 times tables`), creating the same
  deck/publication mismatch and review unresolved. A heuristic scan found 147
  topics whose English deck title still contains internal capitalized words, so
  the exposed population could reach ~147 topics when audits normalize titles.
- **Current disposition under freeze:** `PRI-G01-S1-C01-001`,
  `PRI-G01-S1-C01-004`, `PRI-G02-S1-C02-001`, `PRI-G02-S1-C02-002` remain blocked
  (`no effective edits` or review unresolved on publication-title casing). Do not
  edit rules or publication.json to fix them until freeze ends.

## BD-002 · Gallery figure asset defect is outside editable topic paths

- **Observed:** 2027-01-01 19:50 GMT+8, `PRI-G01-S1-C01-005` review unresolved:
  the registered gallery-only `figures/fig-01.png` has a concrete visible
  numeric-label defect (`Ɛ` instead of `3` on the three-bar branch) in all six
  identical copies (`illustrations.json` SHA-256 `57327b11...`). The card PNGs
  and content are mathematically correct; the figure is not displayed on cards.
- **Cause:** `transaction.editable` only permits `content.json`, `note.html`,
  `review.md` and `png/*`; `figures/*.png` and `illustrations.json` cannot be
  replaced by a topic operation. The gallery asset needs regeneration or
  correction outside the candidate repair interface (or removal/replacement via
  an explicitly authorized shared edit).
- **Invariant:** A registered gallery illustration is part of the supplied
  evidence and must not contain a visible label defect; topic operations must
  either be able to repair such an asset or the audit/review prompt must define
  its disposition (for example flag as unresolved shared asset issue).
- **Repro:** Inspect
  `notes/primary/g01/s1-c01-10以内数的认识/PRI-G01-S1-C01-005/en/douyin/figures/fig-01.png`
  at full resolution; its `illustrations.json` alt describes five sticks branching
  into two and three, and the right label renders `Ɛ` rather than `3`.
- **Estimated affected topics:** at least 1 observed (`PRI-G01-S1-C01-005`).
  There are 616 topics with 3,720 gallery figure files; any legacy gallery asset
  with a visible defect and no editable path will block the same way until the
  disposition is fixed.
- **Current disposition under freeze:** topic blocked; do not change rules or
  skill assets until freeze ends.

## BD-003 · Stale historical review.md evidence blocks candidate review

- **Observed:** 2027-01-01 19:59 GMT+8, `PRI-G02-S1-C02-005` review unresolved:
  `review.md evidence is stale/inconsistent (rows=3/columns=5, cover Fig. 1,
  ZIP/tool/audit claims), so release evidence is not clean`, alongside delegated
  pixel/hash limitations. Audit returned repair/clean candidate changes but the
  review verdict still treated historical review prose as blocking release
  evidence.
- **Cause:** The aggregate review prompt says historical external claims and
  human approval are limitations, not candidate defects, but the reviewer still
  treats stale claims in the committed `review.md` as a release-evidence defect.
  The candidate repair interface only appends hash bindings and repair evidence;
  it cannot rewrite historical claims in `review.md`.
- **Invariant:** Current candidate verification must judge the current content,
  HTML, PNG/manifests and supplied image records; stale historical review claims
  are documented limitations and must not by themselves force an unresolved
  verdict when all required mathematical, semantic, structural and rendered
  checks pass.
- **Repro:** Read
  `notes/primary/g02/s1-c02-.../PRI-G02-S1-C02-005/*/*/review.md` and run the
  normalized audit/review flow; the reviewer quotes the stale `rows=3/columns=5`
  and `Fig. 1` claims while current content/HTML differ.
- **Estimated affected topics:** 998 topics have `ZIP 校验` text and 860 mention
  `阅读稿` in `review.md` (6,426 files); 176 topics have `verify_repair_topic.py`
  or historical review wording. Not all will block, but the population is large.
- **Current disposition under freeze:** `PRI-G02-S1-C02-005` blocked; record
  other occurrences rather than editing prompts until freeze ends.

