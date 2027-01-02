# Automated bilingual bundle review (human approval NOT_RUN)

Topic: OLY-M08-04

Edition: douyin-zh-cn

Fingerprint: c049a7bb77527fdc19658439a32efb6da9de97fffe4a57e2ed7e84237cadd17f

Bilingual bundle hash: d7cbf448f8cc785efd97c59df0ee6d2c546b6f3b634abacb7d71b0bfb085b0df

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
    6
  ],
  "issues": [],
  "evidence": [
    "Page 1: the cover claim is valid: fixing base AB and moving the vertex on a line parallel to AB keeps the perpendicular height constant, so the triangle area stays the same; page 2 supplies the full condition and figure.",
    "Page 2: independently checked the scene coordinates A(0,0), B(6,0), C(2,3), D(5,3), E(2,0). AB is parallel to CD, CE is perpendicular to AB, and triangles ABC and ABD both have base 6 and height 3, so each area is 6×3÷2=9. The explanation S=bh/2 is correct.",
    "Page 3: 6 cm × 3 cm ÷ 2 = 9 cm²; the numerical answer and square-centimetre unit are correct and consistent with the page-2 figure.",
    "Page 4: the practice item gives AB=8 cm and height 4 cm for both triangles. The figure places C and D at the same perpendicular height, and the question does not print the numeric answer. Each triangle has area 8×4÷2=16 cm².",
    "Page 5: the answer 8×4÷2=16 cm² is correct for each triangle; the reason “same base and same height, so equal area” is valid, and the ÷2 reminder is accurate. The answer immediately follows question q1.",
    "Page 6: the recap formula S=bh/2 is correct, and the reminder to use the perpendicular height preserves the necessary geometric condition. The equal-area statement is valid for triangles with equal bases and corresponding heights.",
    "Translation parity: zh-CN and en use identical MathML and the same numerical data (6/3/9 and 8/4/16). The English page-2 lead and caption still state that C and D lie on a line parallel to AB and that moving the vertex keeps h unchanged; the mathematical conditions, page sequence, and feedback are equivalent. No unsupported exam provenance is claimed."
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

## Pi 双语修订记录 · OLY-M08-04 · douyin-zh-cn

- 改动　解除“缺少固定底边、平行线与垂足图形预设”的阻塞：既有受支持的 figure_scene（A/B 底边、C/D 在平行线上、foot 垂足 E、CE⊥AB、right-angle 标记）本身无需重画，真正的问题是第2页图形区 svg/FIGCAPTION 溢出。通过压缩第2页中英文 lead 与 caption 修复：中文 lead“底 b、高 h 不变，沿平行线平移面积不变。”、caption“底 AB 固定，C、D 在其平行线上。”；英文 lead“Base b, h fixed; parallel shift keeps area.”、caption“C and D lie on a line parallel to fixed AB.”；不改变 figure_scene 坐标、约束、公式、题目或数值。六版重新导出，布局、通信、parity、audit、PNG 清单与 ZIP 校验通过。
- 演算　三角形面积 S=bh/2。例：底 6 cm、高 3 cm，S=6×3/2=9 cm²。练习：同底 AB=8 cm、高均为 4 cm 的两个三角形，S=8×4/2=16 cm²，面积相等；练习页未提前给出答案。图形参数：第2页 A(0,0)、B(6,0)、C(2,3)、D(5,3)，AB=6，CD=3 且 CD∥AB（y=3），垂足 E=(2,0)，CE=3 垂直于 AB；第4页 A(0,0)、B(8,0)、C(2,4)、D(6,4)，AB=8，CD=4 且 CD∥AB，高同为 4。顶点沿 y=3（或 y=4）的平行线移动时，到 AB 所在直线的垂直距离不变，故面积不变。
- 独立复核　中英文六版结构、数值、公式与 MathML 一致；build(content.json)==note.html，无 reading-edition 残留；tools/verify_repair_topic.py OLY-M08-04 输出 `"ok": true`；DOM 布局、communication、parity、audit、PNG 清单与 ZIP 校验通过；未改动 publication.json（保持 reviewing）；人工视觉审查 NOT_RUN，现有 PNG 来自 Skill export.py。


## Snowball · OLY-M08-04 · 304927c4f840461094da4ff9a784bbf7

For a fixed base AB of length b and apex X on a line parallel to AB at perpendicular distance h, S=1/2*b*h is constant as X moves along that line. Boundary checks: h=0 gives degenerate area 0; b=0 is not a triangle; moving the apex to a nonparallel line changes area, e.g. base 6 with heights 2, 3, 4 gives areas 6, 9, 12, so parallelism is necessary. Moving the apex outside the base's horizontal span, e.g. X=(9,3) with A=(0,0), B=(6,0), still gives area 9, showing foot location inside AB is not required. Exact coordinate checks: A(0,0), B(6,0), C(2,3), D(5,3), E=(2,0); AB is horizontal, CD has y=3 and is parallel, CE is vertical at x=2 and perpendicular to AB, so both triangles have base 6 and height 3; shoelace gives area ABC=18/2=9 and ABD=18/2=9. Practice A(0,0), B(8,0), C(2,4), D(6,4), E=(2,0) gives base 8, height 4, each area 32/2=16. Numerical examples: 6*3/2=9 cm^2 and 8*4/2=16 cm^2. SVG mapping is exact: card 2/1 clip 450x300 over bounds 9x6 gives scale 50 and origin (205,318), mapping A(205,318), B(505,318), C(305,168), D(455,168), E(305,318); practice clip 471.429x300 over bounds 11x7 gives scale 42.857 and origin (187.143,325.143), mapping A(187.143,325.143), B(530,325.143), C(272.857,153.714), D(444.286,153.714). Right-angle marks and dashed CD/AD/BD/CE match the constraints. Practice card 4 prints no answer 16; unique q1 is paired to card 5 answer_to q1. Empty prerequisites mean unknown, not none.

Replace card 1 in both languages via pages en.1 and zh-CN.1 with complete cover card objects adding the same validated fixed-base/parallel-apex figure_scene already used on card 2 (bounds [-1,8,-1,5]; A(0,0), B(6,0), C(2,3), D(5,3), foot E from C to AB, segments AB/AC/BC accent and AD/BD/CD/CE guide, right-angle R at A-E-C, constraints AB∥CD and CE⊥AB), preserving layout, purpose, eyebrow, title, lead, cue and takeaway and applying identically across all three platforms per language. No caption is added and the figure prints no numeric answer.

Page-specific full-card records cover all six pages for Douyin, WeChat and Xiaohongshu in English and Chinese; all show intact margins, sharp high-contrast cream/paper and dark-green text, and no card clipping or overlaps. Card 1/01: header, kicker, title, lead, AB/CD diagram with solid ABC, dashed ABD/CD/CE and right-angle mark, Notice/先看 and exact footer/counter; A-D labels legible and unobstructed. Card 2/02: title, lead, S=bh/2 in a pale-green box, same diagram, parallel-line caption, Key/关键; caption and footer fit without crop or collision. Card 3/03: example statement, displayed S=(6x3)/2=9, Steps/步骤, 9 square centimetres/平方厘米, counter 03/06; English title wraps final '3' to a second line (a typographic wrap, not clipping/overlap), Chinese title is one line, lower whitespace is blank. Card 4/04: practice wording, A-D diagram with parallel CD and right-angle altitude, caption, Try it/独立做, counter 04/06; no area answer is printed. Card 5/05: answer 16, S=(8x4)/2=16, Reason/理由, Feedback/反馈, counter 05/06; Chinese Xiaohongshu record shows '÷2。' wrapping without overlap, and all text/formula remain legible. Card 6/06: recap text, S=bh/2, Check/判断, Quick recap/速记, counter 06/06; no diagram and no collision. Footers observed: English Douyin 'Douyin 上海初高中数学直通车 @emptyandbetter', English WeChat 'WeChat 上海初高中数学直通车 ID: emptyandbetter', English Xiaohongshu 'Xiaohongshu 初高中数学 ID: 575281238'; Chinese analogues '抖音 上海初高中数学直通车 @emptyandbetter', '微信 上海初高中数学直通车 ID: emptyandbetter', '小红书 初高中数学 ID: 575281238'. Two English-WeChat records transcribe 'emptyandybetter'; the candidate HTML/source and sibling records give exact 'emptyandbetter', so that is a record transcription slip, not a card defect. Preview sheets show six orderly cards plus reduced thumbnails; sheet downscaling and edges are review-aid artifacts. No gallery-only illustration exists under candidate.

Human visual review NOT_RUN. Publication unchanged.
