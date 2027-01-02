# Automated bilingual bundle review (human approval NOT_RUN)

Topic: JUN-G08-S2-C22-007

Edition: wechat-zh-cn

Fingerprint: 9d350953da30463e5242996f1b120ab6c65ca812fbd7a8937726b86bd61cb3d8

Bilingual bundle hash: 3c6f43e7751d39c8c44f21046f9bf7f113befab4902c0a6c11181e0090b35b28

## Independent math agent (both languages)

{
  "verdict": "pass",
  "checked_languages": [
    "zh-CN",
    "en"
  ],
  "checked_pages": [
    1,
    2,
    3,
    4,
    5,
    6,
    7
  ],
  "issues": [],
  "evidence": [
    "zh-CN p2: definition uses exactly one parallel pair; p2 takeaway correctly distinguishes a parallelogram as having two parallel pairs.",
    "zh-CN p3: isosceles trapezium properties checked: equal legs; the two angles at each base are equal; diagonals are equal. These are valid under the stated exclusive trapezium definition.",
    "zh-CN p4: right trapezium is defined by having a right angle; the caution that it need not be isosceles is true and does not assert existence of an isosceles right trapezium.",
    "zh-CN p5: S = 1/2 x (6 + 10) x 4 = 32; height is stated perpendicular to both bases, so the area formula applies.",
    "zh-CN p6-p7: practice S = 1/2 x (5 + 9) x 3 = 21; answer is correct and question_id/answer_to link is exact. No answer leakage on p6.",
    "en pp1-p7: translations are mathematically and pedagogically equivalent; figures/MathML are identical in structure; 'trapezium' is consistently defined as exactly one parallel pair; question_id 'trapezium-area-5-9-3' matches on p6-p7.",
    "Assumptions: all bases and heights are positive, so the area formula and examples are nondegenerate; no domain/endpoint/equality conditions are missing.",
    "Source scope: content matches the supplied topic description and formulas; no invented exam provenance or external data is claimed.",
    "Difficulty: Grade 8 middle-school appropriate; p6 is a direct near-transfer of p5, and p7 immediately provides feedback with a common-error check."
  ]
}

## Visual review (this edition)

{
  "verdict": "pending",
  "issues": [],
  "evidence": [
    "NOT_RUN: visual review explicitly skipped for production"
  ]
}

## Cross-edition comparison (first edition reviewer)

{
  "verdict": "pending",
  "issues": [],
  "evidence": [
    "NOT_RUN: visual review explicitly skipped for production"
  ]
}

## Limits

Agent review is not human proof or platform testing. Publication review fields remain pending until an editor confirms them.


## Pi 双语修订记录 · JUN-G08-S2-C22-007 · wechat-zh-cn

- 改动　第5页例题的方法只列“加、乘、除以2”的操作，未说明为何除以2；第7页常见错误只提漏除以2，未指出把斜腰当高这一核心误区；第4页直角梯形定义易被误解为只有一个直角，且原稿未说明两底平行带来的第二个直角。已在源稿对应字段补充：第5页用两个全等梯形拼成底为两底和、高相同的平行四边形解释除以2；第7页并列这两种常见错误；第4页说明垂直于一底的腰也垂直于另一底。均保留原题、数值、公式与练习，未改图形或MathML。
- 演算　例题：S = 1/2 × (6 + 10) × 4 = 1/2 × 16 × 4 = 32。练习：S = 1/2 × (5 + 9) × 3 = 1/2 × 14 × 3 = 21。面积是两底和乘垂直高的一半；斜腰一般不等于高。两个全等梯形可拼成底为两底和、高相同的平行四边形，其面积是该梯形面积的2倍，故公式中除以2。直角梯形中，一底角为90°时，同旁内角为180°−90°=90°，所以垂直于一底的腰也垂直于另一底。练习提示未给出代入步骤或21，不泄题。
- 另一次模型复核　例题：S=1/2×(6+10)×4=32；练习：S=1/2×(5+9)×3=21，答案卡与练习数值、公式及平方单位一致，MathML结构正确。梯形的定义、等腰梯形关于底角与对角线的性质、直角梯形由平行底推出另一腰垂直关系均成立；阅读稿中的“至少一个直角”等讲解未在卡片中丢失关键结论。练习前一页仅为6、10、4的例题，不是该题原样解答；图集说明AD=6、BC=10、高4与面积例参数相容。中英文条件和结论一致。
- Skill 构建、DOM 边界、PNG 清单及 ZIP 校验通过。人工视觉检查 NOT_RUN。保留 reviewing。


## Pi 双语修订记录 · JUN-G08-S2-C22-007 · wechat-zh-cn

- 改动　第4页直角梯形卡片的总结原文“不一定是等腰梯形 / need not be isosceles”会暗示可能存在等腰的直角梯形；在本文“只有一组对边平行”的定义下，直角梯形一定不是等腰梯形，因此中英文同步改为确定否定，避免隐含条件错误。
- 演算　例题面积：S=1/2×(6+10)×4=32；练习面积：S=1/2×(5+9)×3=21。对于直角梯形，设垂直于两底的腰长为h；若另一腰也为h，则它在两底方向上的水平射影只能为0，于是两腰平行，成为平行四边形，与“只有一组对边平行”矛盾，所以直角梯形不可能等腰。
- 另一次模型复核　已核算：梯形定义“恰有一组对边平行”、底与腰、等腰梯形两底角相等及对角线相等均正确。例题面积 (6+10)×4÷2=32，两个全等梯形可拼成底为6+10、高为4的平行四边形，关键推理完整。练习 (5+9)×3÷2=21；练习页只给条件和提示，没有在前页给出答案，后页答案与公式一致，并正确提示漏除以2、误用斜腰为高及答案为平方单位。直角梯形两腰不可能相等：设垂直腰为h、两底差的绝对值为d&gt;0，则另一腰为√(h²+d²)&gt;h，因此“一定不是等腰梯形”成立，未偷换条件。中英文条件、术语和两处 MathML 结构一致；gallery_alt 中 AD=6、BC=10、从A到BC的高为4与例题数学条件相符。未发现关键解释遗失或需修复的实质缺陷。
- Skill 构建、DOM 边界、PNG 清单及 ZIP 校验通过。人工视觉检查 NOT_RUN。保留 reviewing。


## Snowball · JUN-G08-S2-C22-007 · 1ee895da93fe445bbdd99c6e222c582e

Independent checks: (1) Trapezium definition uses exactly one parallel pair; a quadrilateral with two parallel pairs is a parallelogram, so the exclusive definition is consistent. (2) For an isosceles trapezium with equal legs, the two angles at each base are equal and the diagonals are equal; true under the stated non-parallelogram definition. (3) Right trapezium check: let the perpendicular leg have height h and let d=|upper base-lower base|>0; the other leg has length sqrt(h^2+d^2)>h, so it cannot be isosceles. Parallel bases also give exactly two right angles; if d=0 the figure would be a rectangle/parallelogram, excluded by the definition. Thus 'exactly two right angles' and 'never isosceles' are correct, including the equality/degeneracy boundary. (4) Area: (1/2)(6+10)(4)=32; two congruent copies form a parallelogram of base 16 and height 4 with area 64, so the trapezium area is 32. Practice: (1/2)(5+9)(3)=21, i.e. 21 square units since no specific length unit is supplied. (5) Cover geometry recomputed from scene bounds [-1,11,-1,5] and 600x300 plot: A(1.5,4)->(205,118), B(0,0)->(130,318), C(10,0)->(630,318), D(7.5,4)->(505,118); AD and BC are horizontal and parallel, and the two chevrons are matching single parallel marks. (6) Practice/answer linkage: question_id 'trapezium-area-5-9-3' on card 6 matches answer_to on card 7 in all six content files; card 6 contains no 21 or worked substitution, and card 7 immediately follows with 21.

Replace card 1 in both languages via pages en.1 and zh-CN.1 with complete cover card objects adding a validated exact trapezium figure_scene (bounds [-1,11,-1,5]; points A(1.5,4), B(0,0), C(10,0), D(7.5,4); polygon T=A-B-C-D in accent; parallel-mark PM on pairs A-D and B-C in secondary; parallel constraint on A-D and B-C; axes false; no caption), removing the redundant Key/关键 block so the 440px cover figure fits, and preserving layout, purpose, eyebrow, title, lead, cue and takeaway identically across all three platforms per language. The exact coordinates give AD horizontal length 6 and BC horizontal length 10 with nonparallel legs AB and CD, so the figure supplies cover evidence with unique valid IDs and prints no numeric practice answer.
Replace only blocks[0].text on card 4 via changes en.4.1.text = 'So a right trapezium has exactly two right angles.' and zh-CN.4.1.text = '因此直角梯形恰有两个直角。'. Under the deck's exclusive definition (exactly one parallel pair), the leg perpendicular to both bases creates right angles at both endpoints of that leg, and the other leg is not perpendicular because the bases have unequal length; hence exactly two right angles and no reference to an absent mark.

Per the supplied split-pass image records: Card 01 in all six editions shows the labelled trapezium ABCD with A top-left, D top-right, B bottom-left, C bottom-right, clear labels and one matching parallel chevron on each horizontal base AD and BC; no clipping or collisions. Card 02 shows the definition/Names block cleanly with 02/07; card 03 shows the isosceles Properties block and 03/07; card 04 shows the wrapped right-trapezium text, Spot it and Identify blocks with 04/07; all are sharp and high-contrast. Card 05 shows the stacked 1/2 times (6+10) times 4 = 32 formula and Method/Check text with no collision, 05/07. Card 06 shows the practice prompt, intentional blank workspace, Hint and dashed Try-it block, 06/07, with no visible answer leakage. Card 07 shows 1/2 times (5+9) times 3 = 21, the Common error text and green-accented Correct block, 07/07. Preview sheets show consistent orientation-only copies and are not treated as defect evidence. Gallery-only fig-01 shows ABCD with AD=6, BC=10, vertical altitude 4 and a right-angle marker, with readable labels and no overlap; it is optional archive enrichment absent from cards. Manifests record PASS for all six editions with no page errors, and warn only that A/B/C/D SVG labels fall below 8px at phone preview (computed about 7.7px at 360px); these are non-critical vertex labels and the full-resolution records report them legible. CSS geometry places cover/internal headings within the y=180..1260 central crop region.

Human visual review NOT_RUN. Publication unchanged.
