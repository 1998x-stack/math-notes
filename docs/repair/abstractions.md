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

## SB-018 · Mobile title safe area · v1

The mobile art-direction guidance simulates the platform center-square crop as
y=180..1260 and requires the core title to remain complete. On 2027-01-01,
909 of 1,071 produced topics had interior cards without an eyebrow. With the
mobile `.content` padding-top of 32px beneath the 124px header, those h1 boxes
started at y=156 and lost their top 24px in the simulated crop; eyebrow cards
started at y=232.

`assets/card.css` now gives no-eyebrow mobile content `padding-top:56px;
padding-bottom:8px`, keeping the same 64px inner padding sum so dense cards do
not lose content height while h1 starts at y=180. A dense sample of 65 topics
(the 60 largest decks plus 11 previously failing decks, 3,132 cards across all
six editions) passed the real `audit.py` JS with zero errors and minimum h1 top
y=180; SPEC C05-002 now re-exports. A trial top-only increase with block padding
reduction broke 27 English variants and was replaced by the height-preserving
rule. Real per-topic gates still verify each edition after re-export.

## SB-019 · Contradictory note in the flat-net figure · v1

`_box_net` rendered the visible note `平面展开图：不是同时可见的面` (English
`Flat net: not faces seen all at once`) even though a flat net displays all six
faces simultaneously and the caption, title and aria-label already explain that
it is not a solid view. PRI-G01-S1-C03-001 card 3 therefore contradicted itself
in all six editions; the audit classified it P0.

Both Skill mirrors now render `平面展开图：各面平铺在同一平面` /
`Flat net: faces laid flat in one plane`, retaining the no-count-answer rule.
The solid-figure fixtures require the new wording and reject the old wording.

## SB-023 · MathML mtext leading spaces · v1

PRI-G01-S1-C03-003 card 3 has `<mn>1</mn><mtext> curved side surface</mtext>`,
which the committed HTML and Parity gate preserved but Chromium MathML collapsed,
rendering `1curved side surface` in all English PNGs. Chromium measurement showed
the mtext box width is identical with or without the leading ASCII space unless
`white-space:pre` is set; 1,764 mtext values across 74 topics contain leading,
trailing or repeated whitespace (max length 26, no block layout impact expected).

`assets/card.css` (both mirrors) now sets `math mtext{white-space:pre}`. The
browser fixture builds `<mn>7</mn><mtext> cm</mtext>` and asserts it is wider
than the no-space control. This preserves the original MathML strings without
rewriting lesson content; long mathematical prose in mtext should still be
checked by the existing formula width and gate checks.

## SB-024 · Sphere label clearance · v1

The sphere preset placed `曲面` right-aligned at x=740, y=230 with a horizontal
leader from x=660 to x=500. Chinese "曲面" starts near x=668, but the English
translation `Curved surface` is wider and extends left past the leader and over
the sphere silhouette (circle centre 380,230 radius 140). PRI-G01-S1-C03-004
blocked in audit on that shared geometry defect; the historical cube edge claim
was flagged separately as preserved evidence.

Both mirrors now centre the label below the sphere at x=380, y=445 with a short
vertical leader M380 372 V408. Browser measurement shows label boxes at
y=426..450 for both languages, clear of the silhouette bottom y=370; the English
label spans x=324..435 inside the viewBox. The shape fixture asserts the label
anchor, position and leader clearance. Existing sphere notes re-render on their
next audited repair via stale-render detection.

## SB-025 · Localized, accurate sticks-100 label · v1

`_base_ten_sticks` emitted one fixed English aria/title for every language and
always said `with separate single sticks`, even for sticks-100 which has ten
bundles of ten and no singles. PRI-G01-S2-C02-001 audit traced the inaccessible
schema override and blocked on the shared preset.

Both mirrors now emit a Chinese label chosen by value: all-bundled wording for
100, bundle-plus-singles wording otherwise, with exact `_EN` translations.
Production fixtures require Chinese in zh-CN and English in en, reject the
"separate single" clause for 100, and keep it for 23/45.

## SB-027 · Footer account-name size · v1

The platform branding reference requires 32px account name, 30px platform and
ID, and 28px page index. The mobile footer selector
`.card:not([data-mode=editorial]) footer{font-size:30px...}` had higher
specificity than the V4 `.card footer{font-size:32px}` rule, and
`.brand-name` had no explicit size, so mobile decks inherited 30px. Audits of
PRI-G01-S1-C01-001, C01-002, C01-003 and S2-C02-004 blocked on this shared
defect.

Both mirrors now set `.card footer .brand-name{font-size:32px}`, which wins by
source order for the span without changing platform/ID/index sizes. The browser
fixture builds the student-feed example and checks computed sizes 32/30/30/28.
