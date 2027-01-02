# Automated bilingual bundle review (human approval NOT_RUN)

Topic: JUN-G08-S2-C22-004

Edition: wechat-zh-cn

Fingerprint: 146c097e2bfb19b2c32651f94f03dc9c357eafe23c1f7bfd1617706046f953e0

Bilingual bundle hash: c25c98511682ac10f232bc01cc6fdde01315c261b2f87c410d8157bf027bd664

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
    "Pages 2 and 4: The definition, inherited parallelogram properties, and three rectangle criteria match the topic source; one right angle in a parallelogram forces four right angles via opposite angles equal and adjacent angles supplementary.",
    "Page 3: Coordinates A(0,0), B(4,0), C(4,3), D(0,3) give AC=BD=5; adjacent-side dot products are zero at all four vertices; the scene constraints for right angles and equal diagonals match these calculations.",
    "Page 5: In rectangle ABCD with AB=6 and BC=8, triangle ABC is right at B, so AC=sqrt(6^2+8^2)=sqrt(100)=10; rectangle diagonals are equal, so BD=10. The displayed formula and solution agree.",
    "Pages 6-7: Case A is a parallelogram with equal diagonals, so it is a rectangle by the equal-diagonal criterion; Case B has three right angles, so the fourth angle is 360-3*90=90 and it is a rectangle. Both answers and reasons match.",
    "Pages 1-7: Chinese and English decks have the same seven-page mathematical sequence, identical MathML, identical figure specifications, and matching question_id/answer_to; English wording preserves the conditions and conclusions without adding or omitting mathematical assumptions.",
    "Source scope: The deck uses the grade-eight quadrilateral topic content on rectangle properties and criteria and labels the 6-8-10 work as an example rather than claiming exam provenance."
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


## Pi 双语修订记录 · JUN-G08-S2-C22-004 · wechat-zh-cn

- 改动　源稿中文和英文第5页的例题解法只写“用直角三角形ABC；BD=AC=10”，未说明∠ABC为什么是直角，也未说明AC=10来自勾股定理，关键推理被公式替代。现将解法改为点明∠ABC为直角、由勾股定理得AC=10，再用矩形对角线相等得BD=10；保留原题、公式与数值。
- 演算　矩形ABCD中∠ABC=90°，AB=6，BC=8，故AC²=6²+8²=36+64=100，AC=10；矩形对角线相等，所以BD=AC=10。练习核验：条件甲是平行四边形且AC=BD（AC、BD为对角线），满足判定三；条件乙四边形有三个直角，由内角和360°得第四个角也是90°，满足判定二；结论均正确。
- 另一次模型复核　核验通过。定义“有一个角是直角的平行四边形”及继承性质均正确；由邻角互补可由一个直角推出四角均为直角。三个判定条件完整：平行四边形加一个直角、四边形加三个直角（第四角=360°-270°=90°）、平行四边形加对角线相等。边界核对：一般四边形仅对角线相等（如等腰梯形）或仅一个直角均不能判定为矩形，卡片和练习均保留了平行四边形或三直角等前提，未偷换条件；矩形对角线相等但未必垂直，只有正方形才垂直，结论正确。例题AB=6、BC=8且∠ABC=90°，AC=√(6²+8²)=10，再由矩形对角线相等得BD=10，MathML标签与运算正确。figure_scene坐标A(0,0)、B(4,0)、C(4,3)、D(0,3)满足四邻边垂直，AC=BD=5，等长标记对应AC与BD，参数与约束一致；gallery_alt所称等长对角线交于O在数学上成立，仅核对说明，不据此确认像素或几何。练习条件甲、乙与三个判定逐一对应，答案均为“能”，依据正确，前页没有原样给出该练习答案。中英文条件、术语、结论及公式对应一致；阅读稿中的邻角互补推出四直角、对角线互相平分及AC=10则BD=10等信息，或由卡片继承性质与公式直接得到，或由例题与练习覆盖，无关键条件或推理遗失。
- Skill 构建、DOM 边界、PNG 清单及 ZIP 校验通过。人工视觉检查 NOT_RUN。保留 reviewing。


## Snowball · JUN-G08-S2-C22-004 · 94b65f39f0114f57a5988b1685a35524

Independent proof and boundary checks: In parallelogram ABCD, opposite angles are equal and adjacent angles are supplementary; one 90 degree angle therefore forces all four angles to be 90 degrees, matching card 2. For the figure coordinates A(0,0), B(4,0), C(4,3), D(0,3), adjacent-side dot products are (4,0)·(0,3)=0, (0,3)·(-4,0)=0, (-4,0)·(0,-3)=0, (0,-3)·(4,0)=0, so all four corners are right angles; AC=BD=sqrt(4^2+3^2)=5. Diagonal directions (4,3) and (-4,3) have dot product -16+9=-7, so these diagonals are not perpendicular, consistent with 'not necessarily perpendicular'; a square such as sides (1,0),(0,1) makes diagonals perpendicular, so the statement is correctly qualified. The three tests are valid: parallelogram plus one right angle gives four right angles; a quadrilateral with three right angles has fourth angle 360-3*90=90 degrees; for a parallelogram with adjacent side vectors u,v, equal diagonals give |u+v|^2=|u-v|^2, hence 4u·v=0 and u perpendicular to v. Necessity also holds for each test. Counterexamples confirm the stated hypotheses are needed: quadrilateral (-2,0),(2,0),(1,1),(-1,1) is a non-parallelogram trapezoid with AC=BD=sqrt(10) but is not a rectangle, and quadrilateral (0,0),(2,0),(2,2),(-1,1) has only angle B=90 degrees and is not a rectangle, so equal diagonals alone and one right angle alone are insufficient. Worked example: AB=6, BC=8 with angle ABC=90 degrees gives AC=sqrt(6^2+8^2)=sqrt(36+64)=10, and rectangle diagonals are equal so BD=10; coordinate check A(0,0),B(6,0),C(6,8),D(0,8) gives AC=BD=10. Practice: Case A is a parallelogram with equal diagonals, so test 3 applies and the answer is yes; Case B has three right angles, so the fourth is 90 degrees and test 2 applies, also yes; card 6 states only the conditions and task, while card 7 immediately gives the matching answers. Figure geometry: bounds [-1,5,-1,4] map to a 360x300 clip at equal 60 px/unit scales, giving exact 4x3 rectangle 240x180; AC=BD=5 units=300 px; right-angle paths anchor exactly at the four vertices; equal-length constraint pairs AC and BD are satisfied; label anchors A(230.5,294), B(529.5,294), C(529.5,114), D(289.5,114) lie outside vertices and clear of strokes; all drawing and labels stay within the 760x455 viewBox. Side lengths are positive and examples nondegenerate; no units were supplied, so none were invented.

Replace card 1 in both languages via pages en.1 and zh-CN.1 with complete cover card objects adding the validated exact rectangle figure_scene already used on card 3 (bounds [-1,5,-1,4]; points A(0,0), B(4,0), C(4,3), D(0,3); polygon rect A-B-C-D; segments AC and BD; right-angle marks at all four vertices; equal-mark on pairs AC and BD; four perpendicular constraints and equal_length for AC and BD; no caption), preserving layout, purpose, eyebrow, title, cue, takeaway and zh-CN lead identically across all three platforms per language; shorten only the English cover lead to 'Properties, three tests, one task.' so the 440px cover figure fits without overlap. The figure prints no numeric answer and has unique valid object IDs.

Visual evidence comes from the supplied per-image records for all 55 attachments (full-resolution and phone-scale card views, preview sheets, and the gallery figure). Card 01 across Douyin, WeChat and Xiaohongshu in both languages: header, eyebrow, two-line English or one-line Chinese title, subtitle, rectangle ABCD with D top-left, C top-right, A bottom-left, B bottom-right, both diagonals crossing, four right-angle markers, Goal/学习目标 takeaway, and full footer with 01/07; all sharp, high-contrast and unclipped. Card 02: formula band shows ∠A = ∠B = ∠C = ∠D = 90° completely inside the band; Inherited/继承性质 text wraps cleanly; English heading wraps to two lines on some platforms without clipping; footer 02/07 complete. Card 03: labeled rectangle with AC and BD diagonals and four right-angle markers; caption 矩形ABCD中，AC=BD。 / In rectangle ABCD, AC=BD.; enlarged AC = BD; takeaway and footer 03/07 fully visible on all six. Card 04: three separate test rows/判定一、二、三 all legible with bottom takeaway and footer 04/07; no collisions. Card 05: displayed AC = √(6² + 8²) = 10 has radical bar covering both squared terms, superscript 2s and angle symbol intact; 01 Solution/解法 text fully visible; footer 05/07 complete on all six. Card 06: no diagram; cases/conditions and Task/任务 legible; Chinese 条件乙 split across the line as 条 / 件乙 with both glyphs intact and no clipping; dashed takeaway rule and footer 06/07 fine. Card 07: Case A/Case B/Common slip or 条件甲/条件乙/易错点 with green answer rule and Check answer/核对答案; all six show footer 07/07 with no overlap; Chinese Xiaohongshu card 07 sits close to the footer rule but does not collide or clip. Preview sheets were used only for orientation; their downscaled glyphs, thumbnail edges and blank areas are review-aid artifacts, not candidate defects. Gallery-only fig-01 shows rectangle ABCD with reddish-brown A–C and D–B diagonals, centre dot and O label, four white-filled navy right-angle markers, strong contrast and no clipping; its O label very slightly grazes the rising A–C diagonal but is fully intact and readable. HTML/CSS geometry: cards are 1080x1440 with 72px mobile side padding, overflow hidden, reserved header/footer; all card headings sit well inside the central-square title band y=180..1260 (cover title top about y=254, bottom about y=498 English or y=386 Chinese; internal headings end about y<=355), so the center-square simulation retains core titles. Manifests for all six editions report PASS, seven pages, zero errors, maxGap <=58, and only advisory phone-preview warnings that cover SVG labels A–D are below 8px; supplied visual records nevertheless report those labels clear and legible at phone reading size. No concrete clipping, overlap, contrast, footer, label, crop or counter defect was reported for any standalone card.

Human visual review NOT_RUN. Publication unchanged.
