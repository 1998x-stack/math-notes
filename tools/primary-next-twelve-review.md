# Grade One next twelve editorial revision

Base: 9b551e6bedfebcaf1300dc3559eb0516fde5ea44. Scope excludes the nine IDs in tools/revise_primary_first_nine.py on the independent first-nine branch. Every edit targets six variants; staged export failure retains originals. No publication status is promoted. Independent mathematical review and human visual review remain pending. This branch's workflow produces per-topic commits only after schema, bilingual structure, communication, rendering and manifest checks. A successful CI export is not visual approval.

- PRI-G01-S1-C03-002: Cube: distinguish six congruent square faces from three visible projected faces; net shows six.
- PRI-G01-S1-C03-003: Cylinder: congruent circular bases project as ellipses; rolling is possible on curved side, perpendicular to axis; sliding/tipping possible.
- PRI-G01-S1-C03-004: Sphere: distinguish 3D solid and circular silhouette; rolling on level surface, not a guarantee of motion.
- PRI-G01-S1-C04-002: Counting order: later numbers are larger when counting upwards; equal numbers use =; point faces smaller, open side larger.
- PRI-G01-S1-C05-001: Make ten: 9+6=10+5=15; 8+5=10+3=13; 7+6=10+3=13. Visual ten-frame is a count-preserving partition.
- PRI-G01-S2-C02-001: Counting: 19+1=20, 99+1=100; 58 through 62 are five successive numbers; 100 is three digits.
- PRI-G01-S2-C02-002: Place-value counters: 23=20+3, 32=30+2, 100=1 hundred, 45=40+5.
- PRI-G01-S2-C02-003: Hundred chart convention: 1–10 on first row; right +1, down +10, diagonals +11/+9 only if the actual adjacent cell exists; row-end multiples of ten have different tens digits.
- PRI-G01-S2-C02-004: Two-digit comparison only: compare tens then ones; 100 is outside two-digit scope; equal numbers require =.
- PRI-G01-S2-C04-003: Money: same-unit operations; 1 yuan 2 jiao minus 5 jiao equals 7 jiao, 1 yuan 5 jiao plus 6 jiao equals 2 yuan 1 jiao.
- PRI-G01-S2-C05-001: Carry: align tens and ones, write ones remainder, carry one ten; 38+27=65; 46+38=84; 57+29=86; 100 may require hundreds.
- PRI-G01-S2-C05-002: Borrow: regroup one ten as ten ones, not change total; 52−27=25; 43−18=25; require nonnegative difference for this lesson.

Known source-data issue: the original hundred-chart description assumes all tens digits in a row match. On a chart starting at 1, the last column is an exception. This edit corrects teaching assets only; canonical catalog review is separate.

BLOCKED: the nine historically attempted but unsealed topics remain separate. Do not mark them complete merely because a Skill model now exists. Local queue final-error details and Pi reruns are unavailable in this branch.

## Actual PNG spot-check (second pass)

- On `PRI-G01-S1-C05-001` card 02, the browser rendered U+25CB (open circle) indistinguishably from filled U+25CF in MathML despite the different source codepoints. Replace with visibly distinct circle and square markers, update the legend, and re-export all six editions; check the resulting PNG again.
- On `PRI-G01-S1-C04-002` card 02, replace repeated arrows below each number with a connected MathML arrow chain.
- `PRI-G01-S2-C02-003` failed layout due to paragraph overflow on card 02. Keep the exact 3x3 grid and simplify to one explanatory block.
- The English sphere preset shows `Curved surface` over the leader line and touching the illustration; label placement belongs to the shared Skill. Do not modify a single mirror on this asset-only branch. The mathematical spherical shape is retained; independent visual review remains pending.
- Actual sampled cuboid-net (cube), cylinder, sphere, place-value, regrouping sticks, comparison, money subtraction and addition images were inspected; this is not exhaustive visual approval of 72 editions.
