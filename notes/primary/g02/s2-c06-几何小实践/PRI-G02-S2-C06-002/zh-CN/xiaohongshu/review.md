# Editorial revision: PRI-G02-S2-C06-002

Use age-appropriate axis-free congruent shapes, corresponding segments and a fixed rotation centre; no coordinate transformation formula.

Edition: zh-CN/xiaohongshu

- Content SHA-256: cc0c06fe92ec5525c0cccbb089cf86b9cfa36a425b84cd1405d86d8375161608
- HTML SHA-256: 5da790a45bb41773a474a1b267e780630301a0f43e7826111ee835b0628f44f4
- PNG manifest SHA-256: 21ac2d07093d06a67ad608b91f235419df49e48ebe43a36b2dfcf8107f1de7df
- Prior review SHA-256: fde4095c586d12019ae4746f8f9143be11a3a6a7aedc5c3ce44aded02051564d (historical only; available in Git)
- Schema, bilingual structure, communication and deterministic browser export: PASS.
- Independent math agent on revised assets: NOT_RUN. Editorial findings above are not human approval.
- Human visual and cross-edition visual review: NOT_RUN.
- Publication remains reviewing; math and visual pending.


## Pi 双语修订记录 · PRI-G02-S2-C06-002 · xhs-zh-cn

- 改动　第1页判断问句“绕点或轴”漏掉“固定”这一必要条件；第5页练习A只说“直上直下”，未说明不转动，B的“绕中心”未说明中心固定；第6页答案反馈把转动主体写成“风车”而不是“风车叶片”，且漏“固定中心”。据旋转图与网页稿补足这些条件，并把反馈改为“风车叶片绕固定中心转动”，中英文同步；未改图、公式、区块数或页数。
- 演算　平移：A0(0,0)、A1(2,0)、A2(0,2) 到 B0(4,0)、B1(6,0)、B2(4,2)，三点位移均为(4,0)，边长2、2、2√2不变，朝向不变。旋转：绕O(0,0)逆时针90°，(x,y)→(-y,x)，A1(3,0)→B1(0,3)，A2(0,2)→B2(-2,0)，边长3、2、√13不变，三角朝向改变，直角标记A1-O-B1为90°。练习：电梯竖直直上直下且不转动→平移；风车叶片绕固定中心转动→旋转；A平移、B旋转，与答案页一致。
- 另一次模型复核　已独立核算：平移图中 A 三角形顶点为 (0,0)、(2,0)、(0,2)，B 三角形对应顶点为 (4,0)、(6,0)、(4,2)，均沿 x 轴正方向平移 4 个单位，对应边及朝向不变，引导线 A1→B1、A2→B2 均水平且等长，均在边界 [-1,7]×[-1,3] 内。旋转图中 (3,0) 绕原点逆时针旋转 90° 得 (0,3)，(0,2) 得 (-2,0)，原点固定；两三角形直角边均为 3 和 2，故全等、形状大小不变，A1-O-B1 的直角标记与 90° 旋转一致，均在边界 [-3,4]×[-1,4] 内。中英文卡片、阅读稿和 gallery_alt 的数学说明一致：平移保持方向与朝向，旋转绕固定点或轴且这里具体为逆时针 90°；阅读稿中的“向右平移 4 单位”“逆时针 90°”“旋转后朝向通常改变”等讲解未改变结论，关键判断依据仍能从卡片文字和图示读到。练习 A 电梯为竖直直线移动且不转动，故为平移；B 风车叶片绕固定中心转动，故为旋转；前页例题仅使用推拉窗和钟表，未原样解答该练习，答案页给出了对应理由。术语、适用条件和中英文结论一致，本题不涉及数值单位或 MathML。
- Skill 构建、DOM 边界、PNG 清单及 ZIP 校验通过。人工视觉检查 NOT_RUN。保留 reviewing。


## Snowball asset binding · 77f46ed6ed81425283e5722823effcc4

The preceding asset hashes identify historical revision `68b51e9459014953bfa56dc8b535a2b550fd3dae`. The following digests identify this edition for the current review. Publication and human approval are unchanged.

- Content SHA-256: 0dd8cc502156902a008479e34dd9fe6000c35383a0498f4e9d38387b7b25f0e0
- HTML SHA-256: 89d7d899883e439852d8f26fc4418c4db974d4744615ebe98341a1025a81858e
- PNG manifest SHA-256: 0cb3aa3b51b9ad6fdb5e5b71e4dc742faed15f5d5de19f20a4ca1dabbf7a28ee


## Snowball · PRI-G02-S2-C06-002 · 77f46ed6ed81425283e5722823effcc4

Recomputed all figures from content.json and note.html. Cover: A=(0,0),(2,1),(1,2); B=A+(3,0)=(3,0),(5,1),(4,2); C=(0,0),(-1,2),(-2,1) equals a 90-degree anticlockwise rotation of A because (2,1)->(-1,2) and (1,2)->(-2,1); guides A0-B0 and A2-B2 are horizontal of length 3; SVG scale is 66.667 px/unit and all vertices/dots lie inside clip x=80..680,y=84.667..351.333. Card 2: B=A+(4,0), legs 2,2 and hypotenuse 2*sqrt(2) stay unchanged, guide lengths are 4; SVG scale is 75 px/unit, extents x=155..605,y=143..293 plus r=6 stay inside clip x=80..680,y=68..368. Card 3: green A=(0,0),(3,0),(0,2); red B=(0,0),(0,3),(-2,0)=R90_CCW(A), so both are congruent right triangles with legs 3 and 2, hypotenuse sqrt(13), area 3; SVG x=350+60x,y=308-60y maps extents to x=230..530,y=128..308 with r=6 inside clip x=170..590,y=68..368; right-angle marker (378,308)-(378,280)-(350,280) has 28 px legs and marks 90 degrees. The batch report of an inconsistent rotation is specifically refuted: the red 3-vertical/2-horizontal and green 3-horizontal/2-vertical triangles are the same shape and size rotated 90 degrees; their overlap along x=0,y in [0,2] is a boundary consequence of that exact rotation, and the text calls the shared vertex the fixed centre, not the sole shared point. Card 4 slide=translation and clock hand=rotation are correct; Card 5 A elevator=translation, B pinwheel=rotation; Card 6 is the immediate answer_to q1 with no earlier answer label. All six editions share identical figure geometry and prose within each language, with only platform/footer metadata differing. Exact footers and 01/06-06/06 counters match Douyin, WeChat and Xiaohongshu identities with no cross-platform leakage. Center-crop geometry: internal h1 starts at y=64+60(header)+56(content pad)=180; longest English title card 2 wraps two lines to about y=355; cover h1 starts about y=253 and ends at or before y=386; all core titles fall inside y=180..1260, while footers start about y=1325 and are allowed to be cropped. Approximate WCAG contrast: ink/paper about 9.8:1, muted/paper about 5.7:1, accent/paper about 5.3:1, secondary/paper about 5.6:1.

Replace card 1 in both languages with the complete cover card objects supplied as pages en.1 and zh-CN.1, adding a clip-safe figure_scene that shows original triangle A, its translated copy B with horizontal guide segments, and its 90-degree rotated copy C about their shared vertex, while removing the redundant cover question block so the cover keeps title, lead, takeaway and the evidence figure. Apply identically to all three platforms.
Preserve the historical review and append verified current hashes with the prior commit.

Page-specific records: card 01 cover in all six editions shows three dotted triangles (left rotated red, middle green, right translated red) with two horizontal dashed guides; title, eyebrow, subtitle and footer are crisp, high-contrast and unclipped. Card 02 shows congruent green/red right triangles with horizontal dashed guides; the English title wraps cleanly onto two lines; body and footer have no collisions. Card 03 shows red/green right triangles meeting at the bottom shared vertex with a right-angle marker; the EN WeChat pass queried the different leg proportions, but exact 90-degree rotation resolves this and no text collision or clipping is recorded. Cards 04-06 are text-led example, practice and answer cards; all lines, Chinese glyphs, account names, counters and rules are legible and unclipped with strong dark-green-on-cream contrast. EN WeChat card 06 records only a faint top-edge speck, not affecting text or graphics. The six preview sheets confirm order, titles and footers at reduced scale only; gallery fig-01 shows green/red translated triangles with arrow and dashed guides, and fig-02 shows the shared pivot, rotated red/green triangles and curved rotation arrow, both complete and high-contrast. No concrete page-specific crop, overlap or missing-glyph defect remains; the single card-03 defect report is refuted by the exact coordinate and congruence check above.

Human visual review NOT_RUN. Publication unchanged.
