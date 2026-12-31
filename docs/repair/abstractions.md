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
