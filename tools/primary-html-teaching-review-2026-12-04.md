# Primary HTML teaching audit, 2026-12-04

Baseline: c5e6e3a5fe45d45a35386fbd8de514cb16a37d17. Git tree has 52 complete topic directories / 312 note.html editions (32 G01, 15 G02, 5 G03); file existence is not a publication or review claim.

Read both Xiaohongshu HTML editions for six latest topics; read Chinese Xiaohongshu HTML for 15 additional topics. See candidate script EVIDENCE for six targeted changes. Additional observations:
- G01-S2-C07-001: counts correct; pictograph needs aligned rows.
- G02-S1-C02-003: distinguish rows vs columns and equal sharing vs grouping; verify diagram.
- G02-S1-C02-004: quotient facts correct; clarify exact divisions.
- G02-S1-C03-001: products correct; replace comma-separated multiplication table with aligned grid.
- G02-S1-C03-002: correct examples; explicitly qualify positive divisor and nonnegative remainder.
- G02-S1-C05-002: show orthographic silhouettes alongside cylinder, rather than projection alone.
- G02-S1-C06-001: enumeration correct; use ordered matrix, avoid duplicates.
- G02-S2-C01-001: precedence examples correct; scope left-to-right to no parentheses.
- G02-S2-C02-001: regrouping correct; depict ten hundreds as a thousand.
- G02-S2-C02-002: place values correct; Chinese numeral reading rules are language-specific.
- G02-S2-C03-003: time calculations correct; include seconds-hand dial.
- G02-S2-C04-001: addition correct, but lacks actual column arithmetic.
- G02-S2-C04-002: subtraction correct; add borrowing-column diagram; clarify that a zero does not always require borrowing.
- G02-S2-C05-001: approximate mass examples, not fixed mass; show scale and units.
- G02-S2-C05-003: conversions correct; include reverse conversion and unit comparison.

Not yet reviewed: 31 remaining topics; remaining platform editions, screenshots, independent math review and local queue reconciliation. Candidate changes are not evidence of successful rendering until the scoped workflow completes and manifests are read back. No publication approval asserted.

## Candidate validation after main synchronization (2026-12-04)

- Base synchronized with main at `aae3e268af6ddef27fb16d27b7a66f8605e067a3`. Repaired an invalid cover-block edit, several Chinese/English numeric parity differences, and an overflowing English geometry visual.
- Six-topic preflight now checks schema and bilingual structure for all planned editions *before* any rendering.
- [Primary HTML teaching pass run 47343754399](https://github.com/1998x-stack/math-notes/actions/runs/47343754399): **success**. Rendered all six zh-CN/en × Xiaohongshu/Douyin/WeChat editions (36 editions, 252 PNG cards); the generator checked per-edition manifest status, page counts, filenames and SHA-256 checksums before applying. Catalog, schema, unit, browser and edition matrix validation also completed.
- Read back all 12 Xiaohongshu manifest files at candidate SHA `68b51e9459014953bfa56dc8b535a2b550fd3dae`: 12/12 PASS, no page-level errors. Card counts per language/platform are 6, 8, 8, 7, 7, 6 respectively.
- Independent arithmetic and rule spot-checks: 400×3=1200, 249×4=996, 486×3=1458, 52÷4=13, 42÷4=10 remainder 2, 128÷4=32, 408÷4=102, and 1900/2000/2023 leap-year classification.
- Visual spot-inspection of ten actual generated PNG cards (seven Chinese and three English: regrouping, column multiplication, long division, year cases, zero quotient, translation and rotation) found no visibly clipped text or broken diagrams. This is **not** a review of every PNG.
- Residual non-blocking warnings: large inter-section gap on cover cards, and some spacing warnings on the geometry visual cards. Keep as a layout polish follow-up.
- The six topics remain `reviewing`, with `math: pending` and `visual: pending` in `publication.json`. No independent human sign-off, full 252-image visual approval, or public publication approval is claimed. This PR merges reviewed *candidate assets*, not a release-state change.
