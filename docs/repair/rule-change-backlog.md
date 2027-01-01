# Rule-change backlog (freeze released 2027-01-01 21:45 GMT+8)

Freeze declared by monitor at 2027-01-01 19:45 GMT+8 and released at 2027-01-01
21:45 GMT+8: `checkpoint.json` then reported `verified=31, regression=5,
unresolved=16, pending=1086, audited=52` with no shared-rule invalidation in the
freeze-period batches. The entries below remain open for one planned,
coordinated post-freeze fix + re-verification; they were recorded during the
freeze without touching rules digest paths or invalidating receipts.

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
  deck/publication mismatch and review unresolved. During the remainder of the
  freeze the same conflict blocked `PRI-G01-S1-C05-001` (`Make Ten` vs
  `Make ten`), `PRI-G01-S2-C02-001` (`Cross a Ten to 100` vs
  `Cross a ten to 100`), `PRI-G01-S2-C02-003` (`Hundred Chart` vs
  `Hundred chart`), `PRI-G01-S2-C02-004` (`Comparing Numbers` vs
  `Comparing numbers`), and re-blocked `PRI-G01-S1-C02-002`. A heuristic scan
  found 147 topics whose English deck title still contains internal capitalized
  words, so the exposed population could reach ~147 topics when audits normalize
  titles.
- **Current disposition under freeze (released):** blocked topics:
  `PRI-G01-S1-C01-001`, `PRI-G01-S1-C01-004`, `PRI-G01-S1-C02-002`,
  `PRI-G01-S1-C05-001`, `PRI-G01-S2-C02-001`, `PRI-G01-S2-C02-003`,
  `PRI-G01-S2-C02-004`, `PRI-G02-S1-C02-001`, `PRI-G02-S1-C02-002`. Includes
  both no-effective-edit and review-unresolved cases; left blocked pending the
  coordinated post-freeze fix and re-verification.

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
- **Estimated affected topics:** 4 observed (`PRI-G01-S1-C01-005` fig-01
  `Ɛ` label; `PRI-G02-S1-C04-001` fig-01 `□` vertex label and cover
  spacing/sub-8px advisories; `PRI-G01-S2-C02-004` fig-01 shows four ones for
  45 while label says `45 > 38` and alt text claims five ones, SHA-256
  `9d1f84e91f176abf6ae40349954661e932492f6cc7ba9de82ab6cc72af36ff27`). There
  are 616 topics with 3,720 gallery figure files; any legacy gallery asset with
  a visible defect and no editable path will block the same way until the
  disposition is fixed.
- **Current disposition under freeze (released):** blocked topics include
  `PRI-G01-S1-C01-005`, `PRI-G02-S1-C04-001`, `PRI-G01-S2-C02-004`; do not edit
  rules or skill assets until the coordinated post-freeze fix.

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
  Additional observed blockers during the freeze: `PRI-G02-S1-C02-005` and
  `PRI-G02-S1-C02-001` (review cited no supplied ZIP/independent validation
  report and historical `review.md` claims).
- **Current disposition under freeze (released):** `PRI-G02-S1-C02-005`,
  `PRI-G02-S1-C02-001` blocked; leave historical prose untouched and record
  other occurrences until the coordinated post-freeze fix.

## BD-004 · Split image-pass glyph misread creates an unresolvable conflict

- **Observed:** 2027-01-01 20:19 GMT+8, `PRI-G02-S1-C04-002` review unresolved:
  two zh-CN image passes read the caption symbol as `⊥` while zh-CN WeChat and
  both English passes read `∟`; the reviewer could not recheck pixels and blocked.
- **Cause:** Current content and all six rebuilt PNGs use `∟`. I independently
  re-rendered all six editions and compared pixels above the footer: douyin,
  xiaohongshu and wechat are pixel-identical within each language, so the two
  passes misread the same glyph. The aggregate review has no deterministic
  pixel-crop tool or rule that lets a confirmed identical-pixel fact refute a
  batch misread.
- **Invariant:** A batch glyph transcription conflict must be resolved against
  the actual full-resolution images / identical-pixel evidence rather than
  forcing unresolved when the candidate is provably coherent.
- **Repro:** Extract the `AUDIT`/`REVIEW-IMAGES` records for op on
  `PRI-G02-S1-C04-002`; rebuild its card 02 from content and compare the three
  zh-CN PNGs above the footer (diff bbox `None`). Caption is
  `直角是90°；符号∟表示直角。`
- **Estimated affected topics:** at least 1 observed; any unique glyph misread in
  one of the two-image batches can trigger the same noise. `PRI-G02-S1-C04-002`
  re-blocked on the same conflict again at 2027-01-01 21:27 GMT+8.
- **Current disposition under freeze (released):** topic `PRI-G02-S1-C04-002`
  blocked; leave prompt unchanged until the coordinated post-freeze fix.

## BD-005 · Shared cylinder preset wording flagged as stage-inappropriate unresolved

- **Observed:** 2027-01-01 20:35 GMT+8, `PRI-G01-S1-C03-003` audit returned
  `outcome: unresolved` with limitations noting the shared cylinder preset's
  visible note/title still says `投影` / `平行全等` (projection / parallel
  congruent), more advanced than Grade One, even though mathematically accurate
  and caption-simplified. Audit treated the shared preset wording as unresolved
  instead of clean/repair, blocking the topic.
- **Cause:** The shared cylinder generator's fixed visible labels/aria wording
  are not candidate-editable; audit classified a stage-polish note as blocking.
  The prompt already distinguishes shared-component defects; this is a
  disposition/value judgment that needs an explicit rule (shared stage-polish is
  a limitation unless it causes a mathematical/lesson defect).
- **Invariant:** Stage-appropriate wording defects in shared generated SVG
  figures must either be repairable by topic content or recorded as a documented
  shared limitation that does not force unresolved when the lesson mathematics
  and captions are accurate.
- **Repro:** Rebuild/audit `PRI-G01-S1-C03-003`; inspect cylinder SVG note/title
  and audit outcome/limitations. Cylinder preset is used by 1 observed topic
  here; scan all produced topics for `figure: cylinder` / cylinder scenes for the
  full population (counted below).
- **Estimated affected topics:** 6 produced topics reference the cylinder preset
  (`PRI-G01-S1-C03-003` observed blocked; also `PRI-G02-S1-C05-002`,
  `PRI-G06-S2-C03-001`, `PRI-G06-S2-C03-002`, `PRI-G06-S2-C03-005`,
  `SUP-PRI-028`).
- **Current disposition under freeze (released):** blocked topics include
  `PRI-G01-S1-C03-003` (re-blocked on shared cylinder geometry, see BD-006);
  leave Skill and prompt unchanged until the coordinated post-freeze fix.

## BD-006 · Cylinder preset guide-stroke/label collision is outside candidate paths

- **Observed:** 2027-01-01 21:37 GMT+8, `PRI-G01-S1-C03-003` audit returned
  `outcome: unresolved`: the visible cylinder card 2 has a guide-stroke/label
  collision that requires a shared Skill figure-generator change outside
  candidate paths; it cannot be minimally repaired through candidate text fields
  without removing/replacing the generated cylinder figure.
- **Cause:** The shared cylinder preset draws a label over or through a guide
  stroke; topic repair cannot edit the generated figure generator or SVG asset
  path.
- **Invariant:** Shared generated figures must keep labels clear of guide
  strokes; when a shared geometry collision is found, it must be fixed once in
  the Skill generator and all topics using it re-verified.
- **Repro:** Rebuild `PRI-G01-S1-C03-003` and inspect card 2 cylinder figure;
  `AUDIT`/`REVIEW-IMAGES` records describe the guide-stroke/label collision.
- **Estimated affected topics:** 6 produced topics reference the cylinder preset
  (`PRI-G01-S1-C03-003`, `PRI-G02-S1-C05-002`, `PRI-G06-S2-C03-001`,
  `PRI-G06-S2-C03-002`, `PRI-G06-S2-C03-005`, `SUP-PRI-028`).
- **Current disposition under freeze (released):** `PRI-G01-S1-C03-003`
  blocked; fix generator in coordinated post-freeze change.


