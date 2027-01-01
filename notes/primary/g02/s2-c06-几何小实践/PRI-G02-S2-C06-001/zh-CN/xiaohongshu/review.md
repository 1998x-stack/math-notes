# Editorial revision: PRI-G02-S2-C06-001

Reflection about any line through the circle centre preserves the circle; a line missing its centre changes the centre and cannot preserve it.

Edition: zh-CN/xiaohongshu

- Content SHA-256: 15ed43962ffec5bff900e74c07d459ec60c798bc20b40156aedef44e542bad61
- HTML SHA-256: f80bcb2bed2d4dae799586ee94cdf1d963de0212d47f71bf739b844109b327b0
- PNG manifest SHA-256: a4a3eb4795a5cc841a0b2e3257512aa5a0edfe45a3dee85c8f192d8317c3dadb
- Prior review SHA-256: fcd79d043b545a21826d368e3bcb9aad363a01358af6d29a7ce55db39d1b1dc9 (historical only; available in Git)
- Schema, bilingual structure, communication and deterministic browser export: PASS.
- Independent math agent on revised assets: NOT_RUN. Editorial findings above are not human approval.
- Human visual and cross-edition visual review: NOT_RUN.
- Publication remains reviewing; math and visual pending.

## Pi 双语修订记录 · PRI-G02-S2-C06-001 · xhs-zh-cn

- 改动　解决历史异议中阅读稿第6—7页仍保留旧“长方形沿对角线折是否对称轴”题目（且第5页已作答）并丢失最终卡片等腰三角形推理的问题：将第6页练习改为等腰三角形情境“等腰三角形ABC中，AB=AC，D是BC中点。沿AD折，两边能完全重合吗？”，第7页答案改为“能完全重合 / The halves match”，lead 给出“BD=CD，AD公共，SSS得△ABD≌△ACD；沿AD对折B与C重合。”，block 补“AB=AC，D是BC中点，所以BD=CD；又AD=AD，△ABD≌△ACD。”，takeaway“AD是BC的垂直平分线，也是对称轴。”；六版中英文同步。全部阅读稿同步吸收：封面 lead/判断 block；第2页对称轴定义与正方形竖直中线例；第3页四条虚线说明；第4页只有横竖对称轴；第5页试折线≠对称轴；第8—10页圆的折叠、过圆心判定与总检查；归档三张阅读稿图（illustrations.json，sha256 bc53c86c…/18382dd0…/e1f5de7f…），清除 text_only_cover。六版重新导出，布局、通信、parity、audit、PNG 清单与 ZIP 校验通过。
- 演算　正方形 A(0,0)、B(2,0)、C(2,2)、D(0,2)：对称轴为 x=1、y=1 及两条对角线 y=x、y=2−x，共4条，反射后顶点集合不变。非正方形长方形 A(0,0)、B(3,0)、C(3,2)、D(0,2)：对称轴为 x=1.5、y=1，共2条；沿对角线 AC（y=2x/3）反射 B(3,0) 得 (15/13,36/13)≠D(0,2)，故该对角线不是对称轴，两半不能完全重合。等腰三角形 ABC 中 AB=AC，D 为 BC 中点：BD=CD，AD 公共，SSS 得 △ABD≌△ACD；且 A、D 均在 BC 的垂直平分线上，AD 垂直平分 BC，沿 AD 对折 B 与 C 重合，AD 是对称轴；第5页未提前解答该题。圆：过圆心的任意直线把圆分成两个全等半圆，是对称轴；不过圆心的直线两侧不能完全重合，不是对称轴；圆有无数条对称轴。
- 独立复核　中英文六版结构、数值、图形坐标/约束与文本一致；build(content.json)==note.html，无 reading-edition 残留；tools/verify_repair_topic.py PRI-G02-S2-C06-001 输出 `"ok": true`；DOM 布局、communication、parity、audit（无 text_only_cover）、PNG 清单与 ZIP 校验通过；illustrations.json 三张图哈希与 figures/fig-01..03.png 一致；未改动 publication.json（保持 reviewing）；人工视觉审查 NOT_RUN，现有 PNG 来自 Skill export.py。


## Snowball asset binding · 71242d9c885240629565706d5876a45e

The preceding asset hashes identify historical revision `2c9a2901f23886f84cf0854df071146d5449f66c`. The following digests identify this edition for the current review. Publication and human approval are unchanged.

- Content SHA-256: ad0ba33fb491edf53696dd25fee86b7aaa8f5e25e622687cc7909ebd697bdf6c
- HTML SHA-256: 4fb0426998ed07352827fafbd5818308d20af97fed5ce9f63e4abed3226158cf
- PNG manifest SHA-256: a22e4164ab98d020c812e9f23a65a79b060a8478cdce92ca7a4d86e2ae25582b


## Snowball · PRI-G02-S2-C06-001 · 71242d9c885240629565706d5876a45e

Re-derived all claims. Square A(0,0),B(2,0),C(2,2),D(0,2): axes x=1, y=1, y=x, y=2-x; each reflection permutes the vertex set, count 4. Rectangle A(0,0),B(3,0),C(3,2),D(0,2): axes x=1.5 and y=1 only; reflection of B(3,0) in diagonal AC (2x-3y=0) is (15/13,36/13), which is not D(0,2), so the diagonal is not a symmetry axis; horizontal/vertical reflections map the vertex set onto itself. Isosceles triangle: place B=(-1,0), C=(1,0), D=(0,0), A=(0,h), h>0; AB=AC=sqrt(1+h^2), and reflection in AD (x=0) swaps B and C and fixes A,D. SSS: AB=AC, BD=CD=1, AD common, so triangles ABD and ACD are congruent, angle ADB=angle ADC=90 degrees, hence AD is the perpendicular bisector of BC and a symmetry line; h=0 would be degenerate and is excluded by 'triangle'. Circle centre O radius r: any line through O preserves the circle (reflection maps every point at distance r from O to distance r from O); a line at positive distance d from O sends O to a distinct O', so the reflected circle is a different circle and is not a symmetry. Infinitely many lines pass through O. Checked SVG/scaling geometry: cover and square use bounds [-0.4,2.4]x[-0.4,2.4] in clip 300x300 at 107.143 px/unit; endpoint F(y=2.2) maps to y=89.429 with r=6 top at 83.429>68, E(y=-0.2) maps to y=346.571 with r=6 bottom at 352.571<368. Rectangle bounds 3.8x2.8, scale min(407.143/3.8,300/2.8)=107.143; x=0 maps 219.286, x=3 maps 540.714 within clip 176.429..583.571; y range 110.857..325.143 plus/minus 6 stays within 68..368. No scene marker or stroke clipping. All six manifests report status PASS with zero page errors; warnings are only optical-balance large-gap notices on visual cards (en maxGap up to 213, zh up to 196), not overflow. All six content files have identical math, coordinates, card order, purposes, question_id q1/depth-q1 and matching answer_to links; only the platform field/footer differs.

Replace card 1 in both languages with the complete cover card objects supplied as pages en.1 and zh-CN.1, adding a clip-safe figure_scene showing a 2x2 square with a dashed vertical fold line through its midline and removing the redundant definition block so the cover keeps title, lead, takeaway and the evidence figure. Apply identically to all three platforms.
Replace the card 3 caption in both languages via changes keys en.3.caption and zh-CN.3.caption to remove the false dashed-style description while preserving the mathematical statement: 'All four lines are lines of symmetry.' and '四条线都是对称轴。'. Apply identically to all three platforms.
Preserve the historical review and append verified current hashes with the prior commit.

Based on the 75 supplied split image-only inspection records (not direct pixel reads in this pass): cards 1–10 in all six editions show complete, high-contrast dark-green-on-cream text, legible headers ('Grade two · Geometry' / 'Primary · Math notes'; '二年级 · 几何小实践' / '小学 · 数学笔记'), consistent page counters, and intact platform/account footers. Card 1 shows a green square with corner dots and a vertical dashed fold through midpoint endpoint dots; cards 3 and 4 show respectively a square with 8 dots and 4 red axes (two midlines, two diagonals) and a wider rectangle with 8 dots and 2 red midlines; card 5 shows a wider rectangle with a dashed bottom-left-to-top-right diagonal and no false symmetry label; cards 6 and 8 contain practice prose only; card 7 renders triangle/congruence glyphs clearly; cards 9 and 10 show correct circle and recap statements. No record reports clipped, overlapping, garbled or mislabelled text. The only visual anomaly noted is a faint tiny dot below 'match.' on en/xiaohongshu/card-10.png, explicitly recorded as an ambiguous rendering artifact, not a readable or structural defect. Preview sheets (six en and six zh sheets) are orderly at phone and thumbnail scales; sheet-only softness/edges are review-aid artifacts. Gallery-only figs 1–3 show an unlabeled square with four dashed axes, a rectangle with two dashed axes, and a rectangle with one dashed diagonal, all legible and consistent with their alt text/metadata; no note.html references fig-0 or any img, so they are unreferenced optional archive enrichment. Records occasionally differ in harmless phrase detail (e.g., miscounting 6 vs 8 dots on a rectangle card, or 'near-square' wording for a computed exact 2:2 square), all reconciled by the SVG geometry (8 points on rectangle cards; exact square).

Human visual review NOT_RUN. Publication unchanged.
