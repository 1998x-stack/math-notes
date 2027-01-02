# Rule-change backlog (freeze #2 released / freeze #3 active from 2027-01-03 02:36 GMT+8)

**Freeze #2 released by monitor at 2027-01-03 02:36 GMT+8; freeze #3 active.**
Release conditions met: `verified=385` (>=30), `regression=0`, 122 consecutive
no-rollback batches, backlog BD-001..BD-024, and no frozen-period rules edits.
Coordinated single rules release commit `2a0eed1adf` implemented BD-011: shared
browser audit probe now accepts wrapped two-line header geometry (`flex-wrap` +
`series-long`) while still rejecting overlapping/out-of-bounds metadata; both
Skill mirrors updated with Playwright regression test. Expected cost:
`verified 385->0`, `stale=392`, `regression=385`; after batched `snowball retry`
of 255 blocked `export failed` / `header metadata overflow` topics,
`regression=640`. Now under **freeze #3**: until `verified >= 380` and 3
consecutive batches without rollback, only topic content/data repairs and
evidence documents are allowed; no further rules-digest path changes.
Freeze #3 status at 2027-01-03 03:44 GMT+8: `verified=22, stale=376,
regression=621, unresolved=85, pending=410, audited=478`; regression
re-verification is recovering verified receipts under release `2a0eed1adf` with
no rollback so far. Historical freeze #2 status at 2027-01-03 02:25 GMT+8:
`verified=385, regression=0, unresolved=327, pending=426, audited=470`; multiple
consecutive batches had no rollback and new backlog entries BD-009..BD-024
exist. Old
blocked topics retried under current rules (`snowball retry`) raised verified
68->78 and cleared 10 of 11 retried topics, with honest re-blocks for current
defects (e.g., card-05 practice leakage, cover-title wrap, export failures). Freeze #2 remains in
force pending monitor release; no further rules-digest change has been made. The previous freeze
was released too early (only two batches; no three-batch no-rollback window), and
the coordinated release `bb53af9ab7` (BD-001..BD-008) invalidated the verified
receipt set (`verified 35->1`, `regression 0->35`, `stale 41`). Effective now:
no edits to any rules-digest path (`tools/`, `tests/`, `.pi/skills/math-note-*`,
`schemas/`, `scripts/*.py`, `data/taxonomy.json`,
`data/research/p0-2026-12-03`, `.claude/skills/**`) or prompt text. New systemic
defects are recorded here and in gotchas only. The only goal is to re-verify the
35 regression topics back to `verified >= 30` under current rules, with honest
blocked/unresolved outcomes where current rules fail. Release requires
`verified >= 30` AND three consecutive batches with no rollback AND a new backlog
entry; any release rule change must be one commit followed immediately by
regression-only re-verification.

Historical note: the 19:45 freeze was declared released at 21:45 when
`verified=31`; that release was premature per the tightened condition above.
The entries below were recorded during the freeze without touching rules digest
paths; BD-001..BD-008 were implemented at 22:15 in `bb53af9ab7` before freeze #2.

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
- **Post-freeze resolution:** `AUDIT`/`REVIEW`/`RULES` now state that `publication.json` title/status is read-only and publication/deck title casing mismatches are limitations; audits may change deck `en.title`/`zh-CN.title` only for a visible deck-title defect, not publication matching. Fixture/coverage recorded in backlog; re-verify blocked topics after regression.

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
- **Post-freeze resolution:** `RULES`/`REVIEW`/aggregate now define a gallery-only illustration absent from all cards as optional archive enrichment: record its visible defects in limitations, not blocking card/lesson findings (card-referenced images still block).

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
- **Post-freeze resolution:** `RULES`/`AUDIT`/`REVIEW` now explicitly treat historical `review.md` ZIP/reading-draft/PASS/NOT_RUN prose as unsupported historical claims in limitations, not current blocking evidence.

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
  re-blocked on the same conflict again at 2027-01-01 21:27 GMT+8 and again in
  freeze #2 at 00:00 GMT+8 (⊥ vs ∟); `PRI-G01-S2-C07-001` also blocked at
  00:03 GMT+8 on a rendered Xiaohongshu English footer transcription conflict.
  Current aggregate prompt guidance did not fully prevent these outliers; keep
  as frozen backlog item. `PRI-G06-S1-C02-003` also blocked at 06:19 on a ZH
  Xiaohongshu card-01 PNG footer duplication report despite clean HTML footer
  markup; `PRI-G06-S2-C03-003` similarly blocked at 07:18 with a reported
  duplicated Chinese account character on zh-CN Xiaohongshu card-06 PNG despite
  correct HTML footer; `OLY-M02-08` similarly blocked at 08:18 on reported
  extra intra-word gap in zh-CN/xiaohongshu card-01 footer despite unspaced
  source and `white-space:nowrap`; reviewer could not resolve stale-render vs
  image-pass misread from metadata alone.
- **Current disposition under freeze (released):** topic `PRI-G02-S1-C04-002`
  blocked; leave prompt unchanged until the coordinated post-freeze fix.
- **Post-freeze resolution:** aggregate review prompt now allows resolving a single-glyph transcription outlier against candidate text/HTML and other full-resolution records; corroborated defects still block. Repro pixel-identity check recorded above.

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
- **Post-freeze resolution:** shared Skill `_cylinder` wording/aria was simplified in both mirrors (`底面是圆，图中画成椭圆` / `Bases are circles, drawn as ellipses`; equal-circle wording) and `AUDIT` treats mathematically accurate shared stage-polish wording as a limitation, not unresolved.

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
- **Additional observation (same shared solid-preset hardcoded-clearance root
  cause):** 2027-01-02 10:32 GMT+8, `OLY-M09-01` blocked with shared cube/cuboid
  preset defects: centered front label at x=309.34,y=282.66 overlaps hidden
  vertical edge 001-011 at x=275.66; cuboid/cube right-guide endpoint is
  hardcoded x=655 for the two-character Chinese label, then localized wider
  English `Right` text is painted before the guide stroke so the stroke crosses
  the label. Both require shared preset coordinate/label-box clearance fixes.
- **Estimated affected topics:** 6 produced topics reference the cylinder preset
  (`PRI-G01-S1-C03-003`, `PRI-G02-S1-C05-002`, `PRI-G06-S2-C03-001`,
  `PRI-G06-S2-C03-002`, `PRI-G06-S2-C03-005`, `SUP-PRI-028`); plus solid
  cube/cuboid preset users such as `OLY-M09-01` (extend scan post-freeze).
- **Current disposition under freeze (released):** `PRI-G01-S1-C03-003`
  blocked; fix generator in coordinated post-freeze change.

- **Post-freeze resolution:** shared Skill `_cylinder` in both mirrors now places the bottom label at y=450 and side label guide at y=262 below the label baseline (bottom guide ends 414, clear of the 450 label); both cylinder geometry tests and mirror sync pass.

## BD-007 · Audit proposed deck-level `en.goal` unsupported by apply_changes

- **Observed:** 2027-01-01 21:46 GMT+8, `PRI-G02-S2-C03-003` audit proposed changes for
  `en.1.lead`, `en.3.lead` and `en.goal` to replace “small mark” with “small division”;
  `pi_repair.apply_changes` rejected `en.goal` as `invalid text field en.goal`, blocking the topic
  even though `goal` is valid deck prose (schema max 120 characters).
- **Cause:** `apply_changes` supported deck `title` (`en.title` / `zh-CN.title`) but not deck
  `goal`; the audit prompt had no deck-goal key instruction. The error is deterministic and
  leaves all proposed card edits unapplied.
- **Invariant:** Every editable deck-level prose field allowed by the content schema must have a
  validated change key, and audit prompt keys must match `apply_changes` exactly.
- **Repro:** Read `PRI-G02-S2-C03-003` latest `AUDIT` event: `changes` includes `en.goal`; invoke
  `pi_repair.apply_changes(decks, changes)` -> `ValueError: invalid text field en.goal`.
- **Estimated affected topics:** observed 1; any audit repairing terminology in deck `goal`
  (likely recurring across bilingual notes) was exposed.
- **Post-freeze resolution:** `pi_repair.apply_changes` now accepts `en.goal`/`zh-CN.goal` (≤120
  chars, prose markup/URL checks, all platforms of that language); `AUDIT` documents the keys;
  `tests/test_pi_repair.py` covers valid goal edits, invalid keys and length limit.

## BD-008 · Long English header series interleaves platform label across wrapped lines

- **Observed:** 2027-01-01 21:52 GMT+8, `PRI-G01-S2-C05-001` review unresolved: multiple English
  image batches report the header reads `Primary maths · Grade One · add and subtract Primary ·
  Math notes` on line 1 with `within 100` wrapped to line 2, splitting the topic phrase around the
  right-aligned platform label. The shared HTML `<header><span>series</span><span>level · note
  </span></header>` uses flex `justify-content:space-between`; when the left series exceeds the
  remaining width, it wraps while the right label stays on line 1.
- **Cause:** Shared CSS flex header has `flex-shrink` shrink the left span to the remaining width
  next to the nowrap platform label, producing an awkward reading order for long series strings.
  English series strings can be up to 70 characters (observed unique series max 69).
- **Invariant:** Header reading order must keep the series phrase contiguous; long series must not
  interleave with the platform label or overflow the header.
- **Repro:** Build a card with `series = "Primary maths · Grade One · add and subtract within 100"`
  using the shared Skill build/CSS; inspect `.card header` span boxes before fix (left wraps to 2
  lines beside right label on line 1). After fix, long series row wraps platform label to a second
  line; >64 characters uses `series-long` 26px and fits without overflow.
- **Estimated affected topics:** 1,571 unique `series` strings exist across notes; longest English
  series 65–69 characters can wrap at 30px. Heuristic affected population is all topics with long
  English series (dozens/hundreds), so regression expansion is conservative.
- **Post-freeze resolution:** both Skill mirrors add `flex-wrap:wrap;row-gap:4px` on header and
  `header.series-long{font-size:26px}`; `build.py` marks series longer than 64 chars with
  `class="series-long"`. `tests/test_pi_repair.py` renders normal/long headers and asserts no
  horizontal overflow and platform label positioned after the series block.

## BD-009 · Place-value figure preset emits English SVG title/aria-label in zh-CN decks

- **Observed:** 2027-01-01 22:22 GMT+8, `PRI-G01-S2-C02-002` audit returned
  `outcome: unresolved`: the shared place-value figure presets emit the English
  SVG `<title>` and `aria-label` `"Place value counter: hundreds, tens and ones;
  each bead represents one unit of its column."` in zh-CN decks
  (`place-value-23`, `place-value-100`, `place-value-45` on cards 2, 5, 7 of
  all three zh-CN editions), although visible column labels are Chinese and
  English editions are correct.
- **Cause:** The shared Skill figure preset (`scripts/figures.py` place-value
  renderer) hardcodes English accessible title/ARIA independent of language;
  candidate content/card edits cannot change generated SVG accessible text.
- **Invariant:** All generated diagram visible labels, `<title>` and
  `aria-label` must follow the deck language; zh-CN decks must not contain
  untranslated English diagram accessible text.
- **Repro:** Search `notes/**/zh-CN/*/note.html` for `Place value counter`;
  cards 2, 5, 7 contain the English `<title>`/`aria-label` in all three
  platforms. `AUDIT` event for `PRI-G01-S2-C02-002` records exact paths and
  strings.
- **Additional observation (same root cause):** 2027-01-01 22:39 GMT+8,
  `PRI-G02-S1-C04-001` audit returned unresolved because the shared `clock-3-00`
  figure generator also emits an English SVG `<title>` and `aria-label` in
  zh-CN decks; candidate card content cannot override generated accessible text.
  `PRI-G02-S2-C03-001` (01:47) also blocked on the shared clock preset emitting
  the fixed English title/aria-label `"Analog clock with hour and minute
  hands."` in zh-CN editions. Same invariant/cause as place-value; do not split
  into a separate gotcha.
- **Estimated affected topics:** 3 observed (`PRI-G01-S2-C02-002` place-value;
  `PRI-G02-S1-C04-001` clock-3-00; `PRI-G02-S2-C03-001` analog clock). Produced
  `note.html` scan currently finds `Place value counter` in 1 topic (6 files)
  and clock preset English accessible titles in the observed topics; extend
  scan post-freeze to all generated figure presets for hidden English
  aria/title in zh-CN decks.
- **Current disposition under freeze #2:** both topics blocked/unresolved;
  leave shared Skill untouched until a single post-freeze release is authorized.

## BD-010 · Audit proposes formula edits through unsupported `changes` key

- **Observed:** 2027-01-01 22:56 GMT+8, `PRI-G02-S2-C03-003` audit returned
  `outcome: repair` with `changes` including `en.2.formula` (a MathML string)
  plus `en.2.title`, `en.2.lead`, `en.2.cue`, `en.2.takeaway`, `en.1.lead`,
  `en.3.lead`, `en.goal`; `pi_repair.apply_changes` rejected
  `invalid text field en.2.formula`, blocking the topic. The same topic was
  previously blocked on `en.goal` (BD-007), which is now accepted.
- **Cause:** `apply_changes` intentionally accepts only existing prose fields
  listed in `CARD_LIMITS`/`BLOCK_LIMITS` plus deck title/goal; formulas must be
  changed through `pages` with complete replacement cards. The audit prompt
  does not explicitly forbid a `formula` change key, so the auditor supplied one
  and caused the whole repair batch (including valid prose edits) to fail.
- **Invariant:** Audit `changes` keys must be restricted to `apply_changes`
  prose fields; any formula/figure/layout change must use a valid `pages`
  replacement, and an unsupported key must never discard valid minimal repairs.
- **Repro:** Extract latest `AUDIT` event for `PRI-G02-S2-C03-003`; `changes`
  contains `en.2.formula`; running `pi_repair.apply_changes` raises
  `ValueError: invalid text field en.2.formula`.
- **Estimated affected topics:** observed 1 (`PRI-G02-S2-C03-003`); any audit
  that edits a formula while repairing terminology can emit `en.N.formula` or
  `zh-CN.N.formula` (formula-bearing cards are common).
- **Current disposition under freeze #2:** topic blocked; do not change
  `pi_repair.py`/prompt during freeze. Post-freeze options: reject/trap formula
  change keys in audit schema with retry guidance, or convert prose+formula
  proposals to valid pages; then re-verify affected topics.

## BD-011 · Shared header flex-wrap change causes `header metadata overflow` export gate failures

- **Observed:** 2027-01-01 22:53 GMT+8, `PRI-G01-S2-C05-001` blocked with
  `export failed`: shared header fix BD-007/BD-008 (`flex-wrap:wrap;row-gap:4px`
  and `series-long` class) made the `en/xiaohongshu` card headers wrap the
  platform label onto a second line; `export.py` manifest reports
  `status: FAIL` for all 6 pages with error `header metadata overflow`.
  Reproduced in a temp copy: 6-page manifest `errors:["header metadata overflow"]`.
  A second regression topic, `PRI-G01-S2-C05-002`, blocked with the same
  `export failed en xiaohongshu` at 2027-01-01 23:45 GMT+8.
- **Cause:** The shared export probe treats a header with the right metadata
  span on a second line/row as overflow, while the wrap fix intentionally moved
  the right label below long series text to avoid interleaving. The probe and
  CSS fix are inconsistent; C05-001's English series (59 chars, 30px) now wraps
  its right label despite being under the `series-long` 64-char threshold.
- **Invariant:** Any shared header wrapping/layout change must pass the
  deterministic export probe on all affected cards; avoiding interleaving must
  not create a gate failure. Gate and CSS must agree on valid two-line header
  geometry and document the expected box/overflow rule.
- **Repro:** Build `PRI-G01-S2-C05-001` en/xiaohongshu with current shared
  Skill CSS/build and run `export.py`; manifest status FAIL, all pages
  `header metadata overflow`. Loop log `/private/tmp/snowball-loop12.log`
  iteration 17 shows `export failed en xiaohongshu`.
- **Estimated affected topics:** 2 observed blocked (`PRI-G01-S2-C05-001`,
  `PRI-G01-S2-C05-002`); any produced topic whose header right span wraps due
  long series (English series strings up to 69 chars; threshold/widths affect
  many) will fail the same probe until CSS/probe alignment is fixed post-freeze.
- **Current disposition:** resolved in coordinated release `2a0eed1adf`
  (2027-01-03 02:36 GMT+8): audit probe accepts wrapped header geometry; both
  Skill mirrors plus Playwright regression updated; 255 blocked export-failed
  topics re-queued via `snowball retry`; regression-only re-verification in
  progress under freeze #3. Residual note: `SEN-G10-S2-C05-001` still fails
  export on a distinct `block child overflow: P` layout gate, not header
  metadata overflow, and remains blocked as a separate layout defect.

## BD-012 · Catalog topics with placeholder-only workspaces block as missing editions

- **Observed:** 2027-01-01 00:52 GMT+8, `PRI-G03-S2-C02-002` and
  `PRI-G03-S2-C03-001` blocked with `unresolved math or missing editions`:
  candidate folders contain only README.md and .gitkeep platform directories;
  there is no content.json, note.html, review.md, publication.json, PNG manifest,
  card PNGs, illustrations, or any edition to audit. Audit correctly refuses to
  create missing decks or publication.
- **Cause:** 1,138 catalog records include 67 topics without note editions
  (placeholder workspaces or uncreated directories); the snowball engine treats
  all 1,138 as audit tasks and stages placeholders. The repair contract allows
  editing existing candidate content/pages but forbids creating missing decks
  in an audit operation, so these can never pass audit without an authoring
  workflow.
- **Invariant:** Queue tasks with no materialized six-edition deck must either
  be routed to a separate authorized topical authoring workflow or explicitly
  classified before audit; audit operations must not fabricate missing decks.
- **Repro:** Count catalog records whose `note_dir` has no `*/*/content.json`:
  67 missing out of 1,138 (sample `PRI-G03-S2-C02-002`, `PRI-G03-S2-C03-001`,
  `PRI-G04-S1-C05-001`, `OLY-M04-01`, `SUP-PRI-032`, `JUN-G06-S2-C07-003`).
  Latest `AUDIT`/`BLOCKED` events for `PRI-G03-S2-C03-001` show README-only
  placeholder evidence.
- **Estimated affected topics:** 67 topics without materialized decks.
- **Current disposition under freeze #2:** blocked as missing editions; do not
  create decks or change queue rules during freeze.

## BD-013 · Pi review returned non-JSON reply causing unclassified JSONDecodeError block

- **Observed:** 2027-01-02 00:51 GMT+8, `PRI-G03-S2-C02-001` passed AUDIT and
  GATES (`ok: true`, 55 images) but the review call logged
  `JSONDecodeError: Expecting value: line 1 column 1 (char 0)` and blocked with
  that raw reason (retry scheduled). The operation had already recorded a clean
  audit and full candidate gates, so the failure is an evaluator response parsing
  issue rather than a topic defect.
- **Cause:** `evaluate.invoke()` parses stripped stdout with `json.loads`
  without catching `JSONDecodeError`; `invoke_reply()` retries only
  `ConnectionError` categories such as empty exit-0 replies. A non-JSON/empty
  provider reply escapes as a raw `JSONDecodeError` and blocks the topic;
  failure classification reports it as JSONDecodeError rather than transient
  evaluator output.
- **Invariant:** Malformed/non-JSON model output must be classified as a
  transient evaluator failure with bounded retry (and durable evidence), not
  treated as a topic blocker; successful gates/audit must remain replayable.
- **Repro:** Read `sb_operations` latest op for `PRI-G03-S2-C02-001` and its
  `failure`/`BLOCKED` events; `detail` shows `kind_name: JSONDecodeError,
  reason: Expecting value: line 1 column 1`. Loop log
  `/private/tmp/snowball-loop14.log` iteration 19 shows the raw error.
- **Additional observation (same evaluator response validation class):**
  2027-01-02 03:27 GMT+8, `PRI-G04-S2-C04-002` blocked with raw
  `visual batch index drift`: split review batch returned row indices not
  matching the assigned attachment indices, and the batch validator raised
  without retrying the batch. The malformed-response retry boundary should
  cover batch index drift as well as JSON parse failures.
- **Additional observation:** 2027-01-02 07:09 GMT+8, `PRI-G06-S2-C02-001`
  blocked with raw `JSONDecodeError Expecting value: line 1 column 1 (char 0)`
  again after gates/split passes—same unclassified malformed-response path.
- **Additional observation:** 2027-01-02 09:49 GMT+8, `OLY-M07-04` blocked
  with raw `KeyError 'images'` (malformed/partial batch JSON missing required
  key) after Pi visual output; same evaluator response-validation class.
- **Additional observation:** 2027-01-02 11:21 GMT+8, `OLY-M13-05` blocked
  with raw `JSONDecodeError Invalid \escape: line 1 column 1292` from malformed
  JSON escape in model response; same evaluator parsing/retry class.
- **Additional observation:** 2027-01-02 15:39 GMT+8,
  `JUN-G06-S1-C01-002` blocked with raw `visual batch fields` (malformed batch
  JSON fields) after visual review; same evaluator response-validation class.
- **Additional observation:** 2027-01-02 16:48 GMT+8,
  `JUN-G06-S2-C05-010` blocked with raw `missing limitations` (reply omitted a
  required review key); same malformed-response validation class.
- **Additional observation:** 2027-01-02 17:07 GMT+8,
  `JUN-G06-S2-C07-003` repeated raw `missing limitations`; same
  malformed-response validation class.
- **Estimated affected topics:** any topic whose Pi review returns empty,
  non-JSON, missing-key, invalid-escape, malformed-fields, or index-drifted
  batch output; 8 observed in freeze #2 (`PRI-G03-S2-C02-001`,
  `PRI-G06-S2-C02-001`, `OLY-M13-05` JSONDecodeError variants;
  `PRI-G04-S2-C04-002` batch drift; `OLY-M07-04` KeyError images;
  `JUN-G06-S1-C01-002` visual batch fields; `JUN-G06-S2-C05-010` and
  `JUN-G06-S2-C07-003` missing limitations).
- **Current disposition under freeze #2:** blocked/retry scheduled; record only.

## BD-014 · Audit page replacement can fail the communication takeaway/action gate

- **Observed:** 2027-01-02 01:06 GMT+8, `PRI-G03-S2-C06-003` audit proposed
  replacement pages adding an area-grid cover figure, then `reexport` failed
  with `communication FAIL zh-CN xiaohongshu ['1: explicit labelled
  takeaway/action required']` and blocked with `export failed`.
- **Cause:** The communication gate requires an explicit labelled
  takeaway/action on page 1; the audit's complete replacement card/page did not
  preserve or provide the required labelled takeaway/cue, so the deterministic
  gate rejected the candidate before review. This is a candidate construction
  defect (audit page replacement), not a rule weakening opportunity.
- **Invariant:** Complete `pages` replacements must preserve required
  communication structure (labelled takeaway/action) and pass `communication.py`
  before commit; audit repair proposals should be rejected/retried with gate
  feedback rather than blocking without an actionable reason.
- **Repro:** `AUDIT` event for `PRI-G03-S2-C06-003` has `pages` adding cover
  figure and shortened lead; loop log iteration 29 shows `communication FAIL
  zh-CN xiaohongshu ['1: explicit labelled takeaway/action required']` during
  `reexport_topic` before export.
- **Additional observation (same audit-gate divergence):** 2027-01-02 01:23
  GMT+8, `PRI-G04-S1-C02-002` audit proposed prose changes
  (`en.4.2.text`, `en.4.takeaway`, `en.5.lead`, `zh-CN.4.2.text`, ...) and then
  export failed with `communication FAIL en xiaohongshu ['4: weighted text
  147.8 exceeds 135; split, not shrink', '5: weighted text 146.0 exceeds 135;
  split, not shrink']`. Audit changes increased weighted text past the
  communication budget; export refused before review.
- **Additional retry observation:** after retrying old block
  `PRI-G04-S1-C02-002` under current rules, its audit changes again failed
  export with weighted text `162.1`, `165.2`, `137.2` over 135 on pages 4/5/7.
- **Additional observation (same audit-repair gate divergence):** 2027-01-02
  03:27 GMT+8, `PRI-G04-S2-C03-001` blocked with raw parity mismatch JSON:
  proposed caption tokens expected `['1','10',...]` but actual
  `['1','=','10',...]` on cards 1 and 4; token parity rejected the audit edit
  and surfaced the raw dict as block reason.
- **Additional observation:** 2027-01-02 04:44 GMT+8, `PRI-G05-S1-C05-002`
  blocked with parity mismatch `{'mismatches': [{'path': '/cards/0/lead',
  'expected': [], 'actual': ['÷','2']}]}`: audit inserted extra `÷ 2` tokens
  into a lead and token parity rejected it.
- **Additional observation:** 2027-01-02 07:23 GMT+8, `PRI-G06-S2-C03-004`
  export failed with `communication FAIL zh-CN xiaohongshu ['1: weighted text
  82 exceeds 80; split, not shrink']` after audit repair.
- **Estimated affected topics:** 5 observed during freeze #2
  (`PRI-G03-S2-C06-003` missing takeaway/action; `PRI-G04-S1-C02-002` weighted
  text over budget; `PRI-G04-S2-C03-001` caption token parity mismatch;
  `PRI-G05-S1-C05-002` lead token parity mismatch; `PRI-G06-S2-C03-004`
  weighted text over budget); any topic where audit `changes`/`pages` violate
  deterministic validators.
- **Current disposition under freeze #2:** topic blocked; do not modify
  evaluator/audit prompt during freeze; record and re-verify later.

## BD-015 · Advisory sub-8px phone-preview SVG label warnings drive review unresolved

- **Observed:** 2027-01-02 01:51 GMT+8, `PRI-G04-S1-C05-003` review returned
  unresolved while explicitly noting `"7.6px phone-scale SVG label warnings are
  a P1 legibility limitation, although records report legibility and captions
  duplicate the labels"` and saying no defect was invented from preview
  scaling. `PRI-G04-S1-C06-002` (01:55) likewise blocked with sub-8px SVG label
  warnings A–F/O plus an unresolved cover-title wrap concern. Earlier
  `PRI-G02-S1-C04-001` also had O/P sub-8px warnings.
- **Cause:** `png/manifest.json` reports advisory `below 8px at 360px phone
  preview` warnings for SVG labels. The reviewer treats these P1 advisory
  warnings as a blocking legibility limitation even when full-resolution records
  report legibility and captions repeat the labels, so topics with small SVG
  labels cannot reach `verified` under current review prompt despite no
  concrete visual defect being alleged.
- **Invariant:** Advisory manifest warnings must have an explicit blocking vs
  non-blocking policy: a topic should block only when a label is actually
  unreadable/clipped in full-resolution or caption evidence, not merely because
  an automated phone-scale advisory fires; if policy is to block P1 warnings,
  shared figure generators must eliminate them.
- **Repro:** Inspect `png/manifest.json` warnings for any of 116 produced topics
  containing `below 8px`/`phone preview`; latest `BLOCKED` reason for
  `PRI-G04-S1-C05-003` and `PRI-G04-S1-C06-002`.
- **Estimated affected topics:** 116 produced topics currently have manifests
  mentioning sub-8px/phone-preview warnings (696 manifest files across six
  variants).
- **Current disposition under freeze #2:** topics blocked/unresolved; do not
  edit reviewer prompt or shared SVG sizes during freeze.

## BD-016 · Review treats English cover-title wrap/slash ambiguity as blocking unresolved

- **Observed:** 2027-01-02 01:55 GMT+8, `PRI-G04-S1-C06-002` audit returned
  `clean` (`changes:{}`, `pages:{}`), gates passed, but review returned
  `unresolved` with `"the English title is within y=180..1260 despite its
  mid-word wrap ... No remaining mathematical or translation uncertainty was
  found beyond the unresolved English cover title defect"`; publication title
  metadata (`Parallel and perpendicular lines`) differs from deck title
  `Parallel/perpendicular` and is recorded as a limitation.
- **Cause:** The review considers the visible English cover title
  `Parallel/perpendicular` (mid-word/slash wrap) a blocking cover-title defect
  even though audit and deterministic gates see no mathematical/semantic defect
  and title geometry passes the center-square bound. There is no explicit
  prompt rule defining whether a slash-separated title wrap or publication
  metadata/title display difference is blocking; it is currently treated as
  unresolved.
- **Invariant:** Cover-title typography decisions (slash wrapping, allowed break
  points, metadata display vs deck title) must have a clear blocking policy;
  mathematical/translation review must not force unresolved on a formatting
  preference when geometry/gates and content are correct, or the title text
  must be repaired if the wrap is deemed a real defect.
- **Repro:** Latest `AUDIT`/`GATES`/`BLOCKED` events for
  `PRI-G04-S1-C06-002`; build/read its `en/xiaohongshu/note.html` card 1 title
  and compare `publication.json` title vs deck title.
- **Additional observation (same cover-title wrap class):** 2027-01-02 02:09
  GMT+8, `PRI-G03-S2-C06-003` blocked in review because English cover title
  `Rectangle/square area` splits mid-word (`Rectangle/squa` / `re area`) on
  card 01 of all three English editions; three full-resolution visual records
  corroborate the split and CSS geometry confirms no hyphenation/break
  opportunity. This is a shared title typography/CSS capacity issue alongside
  G04-S1-C06-002.
- **Estimated affected topics:** 2 observed (`PRI-G04-S1-C06-002`,
  `PRI-G03-S2-C06-003`); any topic with slash-separated/long English deck titles
  or publication metadata differing from deck display title, plus titles wrapped
  at `text-wrap:pretty`.
- **Current disposition under freeze #2:** topic blocked/unresolved; record only.

## BD-017 · Deck-level `series` metadata is not editable through candidate keys

- **Observed:** 2027-01-02 02:40 GMT+8, final remaining regression topic
  `PRI-G03-S2-C04-002` returned `outcome: unresolved`: the English series casing
  (`series` metadata in content.json, rendered in every card header) needs
  correction, but candidate `changes`/`pages` keys only allow card text,
  `en.title`/`zh-CN.title`, `en.goal`/`zh-CN.goal`, and card-only page
  replacements; `series` cannot be changed through the permitted interface, so
  the topic blocked.
- **Cause:** `pi_repair.apply_changes` supports deck `title` and `goal` but not
  deck `series` (schema field rendered by `build.py` into `<header><span>series
  </span>...`); audit has no way to express a series edit, and card-level
  replacement cannot change the shared header series text.
- **Invariant:** Any deck-level visible prose field required by schema that
  audit may need to repair must have a validated candidate change key (or audit
  must be required to treat immutable metadata as limitation); otherwise a
  correctable typography/casing defect forces unresolved.
- **Repro:** Latest `AUDIT`/`BLOCKED` events for `PRI-G03-S2-C04-002`; inspect
  English `content.json` `series` and generated card headers; compare with
  `pi_repair.apply_changes` allowed key regex (`en.title`, `en.goal`, card
  fields only).
- **Estimated affected topics:** 1 observed (`PRI-G03-S2-C04-002`); any topic
  whose deck `series` casing/wording needs repair while cards are otherwise
  clean. A scan of unique series strings found 1,571 across notes, including
  title-case English series variants.
- **Current disposition under freeze #2:** blocked/unresolved; record only.

## BD-018 · Shared angle/arc SVG geometry passes through label regions and sub-8px labels

- **Observed:** 2027-01-02 02:52 GMT+8, `PRI-G04-S1-C06-005` audit returned
  `repair` (proposed adding a card-1 figure and text fixes) but review returned
  `unresolved`: `"the supplied SVG coordinates place the arcs through the label
  regions and the manifest independently records sub-8px phone labels"`. Review
  records confirm visible generation carried the defect; audit did not repair
  the shared figure geometry because it is emitted by shared SVG generation.
- **Cause:** Shared angle/arc SVG geometry places label text overlap/interference
  with arc strokes and outputs sub-8px phone-scale labels; candidate content/page
  edits cannot repair the shared preset coordinates. This overlaps BD-015 (SVG
  label-size policy) but adds an explicit geometry collision (arc through label
  region) requiring shared generator clearance.
- **Invariant:** Generated angle/arc labels must clear all arc/segment strokes
  and satisfy the phone-scale legibility policy in both languages; geometry and
  label-size warnings must be fixed once in the shared generator, then affected
  topics re-rendered/regressed.
- **Repro:** Rebuild/audit `PRI-G04-S1-C06-005`; latest `BLOCKED` reason quotes
  arc/label coordinate overlap and sub-8px manifest warnings; inspect its
  card-2/shared figure SVG and manifest warnings.
- **Additional observation:** 2027-01-02 03:27 GMT+8, `PRI-G04-S2-C04-001`
  also blocked on `page-3 arc/glyph collision`, same shared angle/arc geometry
  class.
- **Estimated affected topics:** 2 observed (`PRI-G04-S1-C06-005`,
  `PRI-G04-S2-C04-001`); all topics sharing the angle/arc figure geometry are
  exposed (extend scan post-freeze).
- **Current disposition under freeze #2:** blocked/unresolved; leave shared
  generator untouched during freeze.

## BD-019 · Audit replacement page can supply invalid figure_scene object rejected by scene validator

- **Observed:** 2027-01-02 03:33 GMT+8, `PRI-G04-S2-C04-004` blocked with
  `figure_scene: invalid scene.objects item` after an audit repair supplied a
  replacement page with a `figure_scene`; the scene validator rejected the
  candidate before repair/commit.
- **Cause:** Audit page construction can produce a `figure_scene` object shape
  rejected by `figure_scene.py` validation; the error is raw and blocks the
  topic instead of feeding validator feedback back to the audit/repair stage.
  This is same audit-repair-vs-validator divergence class as BD-014 but for
  scene schema rather than communication fields.
- **Invariant:** Audit-supplied `pages`/`figure_scene` must conform to the
  shared scene schema before candidate apply; schema errors should be retried
  with concrete validator feedback rather than permanently blocking valid prose
  repairs.
- **Repro:** Loop log `/private/tmp/snowball-loop18.log` iteration 11 shows
  `PRI-G04-S2-C04-004 ValueError figure_scene: invalid scene.objects item`;
  latest `AUDIT` event contains proposed `pages` with the offending scene item.
- **Additional observation:** 2027-01-02 04:45 GMT+8, `PRI-G05-S1-C05-003`
  blocked with the same raw `figure_scene: invalid scene.objects item` after
  audit replacement page; scene schema validation again rejected candidate.
- **Additional observation:** 2027-01-02 10:02 GMT+8, `OLY-M08-03` blocked
  with `figure_scene: scene fields` after audit scene proposal; same scene
  schema validation class.
- **Estimated affected topics:** 3 observed (`PRI-G04-S2-C04-004`,
  `PRI-G05-S1-C05-003`, `OLY-M08-03`); any topic where audit rewrites a page
  with a `figure_scene`.
- **Current disposition under freeze #2:** topic blocked; leave validator/prompt
  untouched during freeze.

## BD-020 · Split image batch returns `conclusive:false` when attachment is not rendered, causing review unresolved

- **Observed:** 2027-01-02 04:02 GMT+8, `PRI-G04-S1-C05-003` review returned
  `unresolved` because required standalone `en/douyin/png/card-07.png` and
  `en-douyin-0.jpg` visual passes had no rendered pixel evidence. GATES reported
  55 images and `REVIEW-IMAGES` recorded 55 rows, but rows 6 and 7 have
  `"conclusive": false` with observation `"Image content was not rendered into
  this environment; the file is only referenced by path and no pixel data could
  be inspected."`
- **Cause:** The image-only batch validator accepts `conclusive: false` rows as
  valid output and does not retry that batch with the images again. The
  aggregate review receives an incomplete visual record set and must mark the
  verdict unresolved because required pixel evidence is missing, despite the
  candidate files/gates being complete. (Provider audit also returned
  `empty response exit 1 ... output token limit` twice on
  `PRI-G04-S1-C06-005` before a later retry succeeded; retry cost is high but
  recovered.)
- **Invariant:** An image batch row that reports the attachment was not
  rendered is an evaluator/infrastructure failure, not a completed inspection;
  the engine must retry that small batch (with bounded backoff) before aggregate
  review, or classify the operation failure transiently without prescribing a
  false topic defect.
- **Repro:** Query latest op for `PRI-G04-S1-C05-003`; `REVIEW-IMAGES` detail
  rows 6 (`en-douyin-0.jpg`) and 7 (`en/douyin/png/card-07.png`) have
  `conclusive:false` and the quoted observation; `BLOCKED` reason says verdict
  unresolved because those passes lacked rendered pixel evidence.
- **Estimated affected topics:** 1 observed (`PRI-G04-S1-C05-003`); any topic
  where Pi image attachment rendering transiently fails in a two-image batch
  (gateway/image capacity). Freeze #2 prohibits changing batch retry rules now.
- **Current disposition under freeze #2:** topic blocked/unresolved; record only.

## BD-021 · Repeated provider output-token truncation leaves active operation and blocks as incomplete visual batch

- **Observed:** 2027-01-02 04:52-05:16 GMT+8, `PRI-G04-S1-C06-005`
  repeatedly failed `audit` and `review-image` with `provider audit/review-image
  empty response exit 1 stderr=Response was truncated: the model reached its
  output token limit.` After two truncated audit attempts the audit succeeded on
  a later retry; gates passed, then review-image truncated; a subsequent manual
  resume ended with `ValueError: incomplete visual batch` and blocked the topic,
  releasing the active operation. Earlier freeze loop exited 76 and left an
  active STAGE operation with no live process until manual `snowball once`
  recovery.
- **Cause:** The gateway model output token limit truncates long JSON
  responses for complex topics/images; `evaluate.invoke` classifies the empty
  truncated stdout as provider error, retry loop can exhaust, and active
  operation remains until a fresh `snowball once` resumes it. When a batch
  returns fewer rows it blocks as `incomplete visual batch` rather than retrying
  the batch with smaller scope/less verbose instruction. This is closely
  related to BD-013/BD-020 (evaluator response validation/retry), but
  specifically output token limit and active-operation recovery across process
  lifetime.
- **Invariant:** Provider output-token truncation must be retried with bounded
  backoff and durable recovery without leaving a permanently active stale
  operation; incomplete visual batches should be retried/truncated-output
  classified transiently rather than blocking a valid topic indefinitely.
- **Repro:** Current blocked record for `PRI-G04-S1-C06-005` shows `incomplete
  visual batch`; loop log `/private/tmp/snowball-loop22.log` and
  `/private/tmp/once-c06*.log` show repeated `provider audit/review-image empty
  response exit 1 ... output token limit`; latest `failure` events in
  `sb_events` record provider failures.
- **Estimated affected topics:** 2 observed (`PRI-G03-S2-C02-001` earlier
  BD-013/BD-020 provider output truncation family; `PRI-G04-S1-C06-005`), plus
  any complex topic whose structured JSON observations exceed model output
  token budget.
- **Current disposition under freeze #2:** blocked/unresolved; no rule changes
  made; queue recovered to active=[] and continued.


## BD-022 · Shared ruler figure question mode leaks answer text in note.html

- **Observed:** 2027-01-02 14:03 GMT+8, `SUP-PRI-002` review unresolved:
  historical review claimed card 4 printed no answer text, but current
  `note.html` inspection shows `10 − 4 = ? cm`; the reviewer reports the ruler
  question-mode leak is generated by a shared Skill component outside candidate
  paths, so it cannot be minimally repaired by candidate text/page edits. All
  six PNG manifests PASS with advisory sub-8px ruler label warnings.
- **Cause:** Shared Skill ruler figure preset in question mode embeds answer
  text (`10 − 4 = ? cm`) into the rendered figure despite question mode
  expectations; candidate repair interface cannot rewrite shared SVG preset.
- **Invariant:** Question-mode ruler figures must not expose the computed answer
  in rendered HTML/SVG; preset question mode needs a shared-Skill fix and
  regression coverage.
- **Repro:** `.state/snowball/tasks/SUP-PRI-002.json` blocked reason quoting
  current `note.html` text `10 − 4 = ? cm`; manifests PASS with ruler label
  warnings on cards 3-5.
- **Estimated affected topics:** at least 1 observed (`SUP-PRI-002`); any topic
  using the shared ruler question-mode preset.
- **Current disposition under freeze #2:** blocked/unresolved; record only.

## BD-023 · Figure child overflow (svg/FIGCAPTION) blocks English editions

- **Observed:** 2027-01-02 16:07 GMT+8, `SUP-PRI-072` blocked with raw gate
  dict: en/xiaohongshu, en/douyin, en/wechat layout card 2
  `['figure child overflow: svg', 'figure child overflow: FIGCAPTION']`, while
  zh-CN editions did not report the same layout failure. All six editions
  had already been rebuilt.
- **Cause:** Shared figure/card layout/CSS sizing causes figure child overflow
  in English editions for this topic's card 2; candidate text/page edits cannot
  change layout CSS or figure container dimensions.
- **Invariant:** Figure children (svg + figcaption) must fit their card layout
  at English text lengths; shared renderer/CSS or figure preset needs bounds
  fix and regression fixture.
- **Repro:** Loop log `/private/tmp/snowball-loop66.log` iteration 7;
  blocked reason in `.state/snowball/tasks/SUP-PRI-072.json`.
- **Estimated affected topics:** at least 1 observed (`SUP-PRI-072`); any topic
  with tall/long-caption figures in English editions.
- **Current disposition under freeze #2:** blocked/unresolved; record only.

## BD-024 · Parenthesized MathML grouping (mrow) renders without grouping in PNG

- **Observed:** 2027-01-03 02:07 GMT+8, `SEN-G10-S1-C02-006` review unresolved:
  candidate `content.json` and `note.html` carry correct MathML grouping
  `mrow(x−1)` and `mrow(x−2)`, yet supplied full-resolution PNG records omit the
  grouping in all six editions, printing false identities on pages 4 and 6.
  All six PNG manifests report PASS; historical review prose is not current
  evidence.
- **Cause:** Undetermined between stale raster export vs MathML/font rendering
  of grouping constructs in the shared Skill/export pipeline; cannot be repaired
  by candidate content/page edits alone.
- **Invariant:** Delivered standalone PNGs must faithfully render the
  parenthesized grouping present in MathML; shared exporter/font pipeline needs
  deterministic regression coverage for grouped expressions.
- **Repro:** `.state/snowball/tasks/SEN-G10-S1-C02-006.json` blocked reason;
  loop log `/private/tmp/snowball-loop131.log` iteration 7.
- **Estimated affected topics:** at least 1 observed
  (`SEN-G10-S1-C02-006`); any topic using grouped MathML expressions rendered
  through the shared raster export.
- **Current disposition under freeze #2:** blocked/unresolved; record only.
