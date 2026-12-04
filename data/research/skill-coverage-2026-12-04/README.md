# Skill coverage and legacy formula audit — 2026-12-04

Source snapshot: `d1955d3a66a83b3089164c0eeeafe9effd40db1e`. Skill snapshot: `d4f5881980ae03aa697dfa21e87412ef91c31a96`.

Workflow and per-topic / per-formula artifacts: https://github.com/1998x-stack/math-notes-design-skill/actions/runs/47256834792

## Inventory

- Canonical topics: 1138; formula records: 2459.
- Expected language/platform slots: 6828; complete file slots: 126; all-six file topics: 21.
- Candidate routing: 162 specific, 349 domain hint, 627 text/MathML.
- Exact numeric relations: 80 pass; 1 false; 2 ambiguous; 2376 require manual semantic conversion.
- Legacy symbolic claims proved: 0. No source formula was automatically rewritten.

## Review flags

| Topic | Formula | Status |
|---|---|---|
| JUN-G06-S1-C02-003 | 12/18 = 12÷6/18÷6 = 2/3 | AMBIGUOUS_NOTATION_REVIEW |
| PRI-G04-S2-C02-003 | 2.080 = 2.08 = 2.8 | EXACT_NUMERIC_FALSE_REVIEW |
| PRI-G06-S1-C02-002 | 2/3 ÷ 3/4 = 2/3 × 4/3 = 8/9 | AMBIGUOUS_NOTATION_REVIEW |

The decimal equality is false (2.080 = 2.08 ≠ 2.8). Fraction expressions need explicit grouping. Candidate routing is not validated diagram fit. File presence does not certify content, math, or visual quality. The report is a dated snapshot, not live state.
