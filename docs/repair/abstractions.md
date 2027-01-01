# Bounded validators

## SB-001 · Solid dots in MathML · v1

In PRI-G01-S1-C01-001, practice card 5 contains eight black dots in one mtext.
The historical formula signature ignores localized strings and the repository's
prose-token comparison keeps numbers but loses these marks. Substituting seven
dots in all three English copies passed both gates on the original branch.
The actual decks have eight. This was an injected regression, so the experiment
does not justify changing the lesson.

`tools/pi_repair.py::dot_groups` reads parsed MathML in main and block formulas
and returns card, field and ordered runs of ●. The bilingual parity gate now
rejects the mutation. The fixture also checks zero marks, one mark, translated
prose, regrouping and malformed XML. Compare the test outcome before and after
the validator commit. Exact runs are required for these matched editions.
A legitimate regrouping needs separate review. This check cannot infer meaning
from other glyphs, SVG, prose or images, or detect two equally incorrect editions.

## SB-003 · Review evidence after a later export · v1

Each of the six editions of PRI-G01-S1-C01-001 and PRI-G01-S1-C01-002 had three
review hashes different from the current assets. The previous checks validated
each PNG against its manifest but did not date the review. All 18 earlier hashes
for the first topic match 678289d337ec130411ff9f640e1b9464a6d7a684. The second
topic's 18 match 9792f49067d4d69b70b7de158d539fa34c271afd. A more recent commit
matched only 12 of 18 in each case. Accepting partial matches would hide HTML drift.

For an existing editorial snapshot, find the manifest hash in review history
with Git pickaxe and verify all three blobs at a single commit. After candidate gates,
append the old commit and current SHA-256 values when needed. Keep previous reviews
intact. Read back the appended triple before independent review. No export is
required for an evidence-only update. Repeating the transformation on identical
assets must produce no changes. No hash claim means this check is inapplicable.
Incomplete, ambiguous or untraceable evidence fails closed. A hash alone cannot
establish mathematical correctness, visual acceptance or human approval.

## SB-014 · Text flush against a left border · v1

In PRI-G01-S1-C01-003 the mobile rule `.card:not([data-mode=editorial]) .takeaway`
reset padding to `18px 0 0` but kept the matcha/lavender `border-left:4px`.
Rendered English cards 2–5 and Chinese cards 3/5 had glyph pixels or antialias
touching x=75/76 immediately next to the 4px rule (x=72..75), while desktop
editorial cards kept 24px padding. The mobile block rule already declared
`border-left:0`; the takeaway rule had omitted it.

`assets/card.css` now resets `border-left:0` for mobile takeaways in both Skill
mirrors, preserving the top accent rule and editorial box. `tools/pi_repair.py::PROBE_JS`
now rejects any element with a visible left border, non-empty text and less
than 1px left padding. The browser fixture proves the check catches the bug and
passes with a 24px gutter. Any shared CSS change re-renders affected editions on
their next audited repair; `verify_repair_topic` rejects stale note.html.
