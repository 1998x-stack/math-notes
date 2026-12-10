# Recent commit depth review — batch 03 (2026-12-10)

Baseline: `d5e7c62d0df4a32185babaa22304a5ea2bc9a5f9` (main after PR #56). Scope follows the ten batch-03 candidates documented in PR #57. Reviewed the actual Chinese and English canonical Xiaohongshu decks; the following authored changes preserve existing examples and add a new independent practice/answer pair in each language. All three platforms are rebuilt by the existing renderer, not hand-edited.

- **PRI-G01-S2-C06-001** — A rotated square remains a square. The comparison rhombus has equal sides but no right angles; exact coordinate polygons are used.
- **PRI-G01-S2-C06-003** — Two congruent right isosceles triangles with aligned legs and coincident right-angle vertices on opposite sides form a larger right isosceles triangle. The reversed endpoint matching can form a parallelogram.
- **PRI-G02-S1-C02-001** — 2+3+4=9, not 2×3=6. Interpret each factor in this convention; no claim that 9 has no multiplication representation.
- **PRI-G02-S1-C04-003** — The intervals are 0°<θ<90° and 90°<θ<180°. All three endpoints are excluded; do not classify 0° as a positive angle.
- **PRI-G02-S1-C05-001** — Facing south, body-left is east. A north-reference map rotated to east-up has south on the right. Map orientation differs from body orientation.
- **PRI-G02-S2-C06-001** — Reflection about any line through the circle centre preserves the circle; a line missing its centre changes the centre and cannot preserve it.
- **PRI-G03-S2-C04-001** — For 12 indivisible sweets grouped into 4 equal integer groups, 3/4 gives 3 groups of 3=9. Preserve divisibility condition.
- **PRI-G03-S2-C06-002** — Assume 8 distinct aligned unit squares placed without overlap inside the 3 cm square; 9 unit squares cover it. An incomplete cover is not its total area.
- **PRI-G03-S2-C06-003** — For a rectangle 5 cm by 2 cm, perimeter 14 cm and area 10 cm². Distinguish boundary length and covered surface.
- **PRI-G03-S2-C06-004** — 2 dm² 35 cm² = 200 cm² + 35 cm² = 235 cm², since 1 dm²=100 cm².

The new rotated-square illustration uses exact coordinates rather than inferred appearance. The paired source changes preserve question/answer adjacency and keep all publication statuses reviewing. The workflow performs schema validation, semantic and structural parity, communication checks, six-edition export, manifest verification, and browser-backed topic audit before committing each topic. It refuses changed baselines and approved/published assets. Each topic is committed separately so the last successful topic is recoverable.

**Evidence boundary:** this document records editorial source analysis and proposed executable revisions, not completed rendering or independent mathematical/human visual review. Inspect the actual workflow logs, commits and final-head CI before merging. A failed or missing workflow is not a PASS. No local BLOCKED queue access; no production flag changes.

## Post-render reconciliation (2026-12-10)

The branch rendering run [48471853373](https://github.com/1998x-stack/math-notes/actions/runs/48471853373) completed successfully, including baseline preflights, browser topic audits and six-edition checks for all ten topics. The final generated asset commit is `ee7fa2d5b4d4df6cedf3e4170878caf17d6f93d3`. The earlier English obtuse-angle overflow was resolved by shortening feedback while preserving strict bounds. The final bot-generated head's pull-request runs 48472312210 and 48472312215 returned `action_required` without jobs; they are not CI PASS evidence. This maintainer-originated documentation commit requests fresh final-head checks without touching the audited asset bytes. Independent mathematics and human visual reviews remain pending. No publication state is promoted.
