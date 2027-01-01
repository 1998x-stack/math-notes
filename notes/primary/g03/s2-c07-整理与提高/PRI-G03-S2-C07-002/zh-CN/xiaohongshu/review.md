# Editorial revision: PRI-G03-S2-C07-002

Separate the perimeter of the rectangular boundary from the enclosed planar region. Require positive side lengths in the same unit for the formulas. Verify both counterexample directions: equal perimeter need not give equal area; equal area need not give equal perimeter.

Edition: zh-CN/xiaohongshu

- Content SHA-256: 07f8c78aa382a2e0e3920e1444570148f81a3af858e7f087089999caebd229ba
- HTML SHA-256: c2fcfb37faa5041b20131f24e0b045b7758e9154452a2cf7edef365cd3330467
- PNG manifest SHA-256: cd9661618ff7dde0dfbc863a0b84c76def478df868438238fcb219545b599f1f
- Prior review SHA-256: e6f8bf532833ded478c52bde255c0acd287e6da8931cdad128d19c1913835b86 (historical only; available in Git)
- Schema, bilingual structure, communication and deterministic browser export: PASS.
- Independent math agent on revised assets: NOT_RUN. Editorial findings above are not human approval.
- Human visual and cross-edition visual review: NOT_RUN.
- Publication remains reviewing; math and visual pending.


## Pi 双语修订记录 · PRI-G03-S2-C07-002 · xhs-zh-cn

- 改动　第1页封面 lead 为残句式且平台文案偏长（baseline 对 douyin/wechat 第1页有 platform_text 警告），中英文均改为更短、更具体的对照问句，压缩文案并保留“围/里面”的核心区别。第4、5页反例原稿只给面积或只给周长，未核验“周长相同”或“面积相同”的关键前提；补上对应乘加算式，中英文数字与运算符序列一致，使反例可独立验证。未改公式、图示、题面与答案。
- 演算　独立计算：第4页 5×3 长方形 P=2×(5+3)=16 cm、S=5×3=15 cm²；4×4 正方形 P=2×(4+4)=16 cm、S=4×4=16 cm²，周长同为16 cm而面积分别为15 cm²与16 cm²。第5页 3×4 长方形 S=3×4=12 cm²、P=2×(3+4)=14 cm；2×6 长方形 S=2×6=12 cm²、P=2×(2+6)=16 cm，面积同为12 cm²而周长分别为14 cm与16 cm。第6页 5×3：P=16 cm、S=15 cm²，单位分别为cm与cm²。练习6×4：P=2×(6+4)=20 cm，S=6×4=24 cm²，第8页答案20 cm与24 cm²正确，单位未混用。
- 另一次模型复核　逐页核算：长方形a、b为正且同单位时，P=2(a+b)、S=ab；5 cm×3 cm得P=2×(5+3)=16 cm、S=5×3=15 cm²。周长同为16 cm的5×3与4×4分别得面积15 cm²、16 cm²；面积同为12 cm²的3×4与2×6分别得周长14 cm、16 cm，反例成立。练习6×4得P=20 cm、S=24 cm²，答案页一致，且此前未原样解答。中英文公式、MathML、单位和术语相符；4×4为正方形，仍属长方形特例。原稿与本稿条件一致，本稿仅补全了比较页的计算过程。阅读稿独有的周长与面积定义、用1 cm²方格铺满的说明及“不能互相推出”的结论，均有前文反例和卡片公式支撑，卡片仍保留关键推理与单位。图形数据A(0,0)、B(5,0)、C(5,3)、D(0,3)确为5×3长方形，边界与多边形对象及说明相符；gallery_alt仅按其中的数学说明核对，不据此确认像素或渲染效果。未发现实质缺陷。
- Skill 构建、DOM 边界、PNG 清单及 ZIP 校验通过。人工视觉检查 NOT_RUN。保留 reviewing。


## Snowball asset binding · af2648d7bb2f48638b756c21f59d42d8

The preceding asset hashes identify historical revision `e65d2cf98ad1c74d4d7e5ad0f0cdba5adee4d9a5`. The following digests identify this edition for the current review. Publication and human approval are unchanged.

- Content SHA-256: cbf401c2e960507d0ebbbb9e515067cea9127565cc6c4bdfc7bdaab85a1faf1e
- HTML SHA-256: c01507a19c007e3a541875cc6761cc97c7468d77ba760c40f9f0164b941ae3d7
- PNG manifest SHA-256: 65a4d675a5174f0966f1881e2214c7b73466fae40794fb29f545a84ee1300cae


## Snowball · PRI-G03-S2-C07-002 · af2648d7bb2f48638b756c21f59d42d8

Independent algebra and arithmetic: for a rectangle with positive same-unit sides a,b, P=2(a+b) and S=ab. Exact checks: (5,3) gives P=2*8=16 cm and S=15 cm²; (4,4) gives P=16 cm and S=16 cm², establishing equal perimeter with different area (the square is a valid rectangle); (3,4) gives S=12 cm² and P=2*7=14 cm; (2,6) gives S=12 cm² and P=2*8=16 cm, establishing equal area with different perimeter. Practice (6,4) gives P=2*10=20 cm and S=24 cm², exactly matching the immediately following answer page. Alternative checks: among rectangles with perimeter 16 (a+b=8), area 15 versus 16 differs; among rectangles with area 12, side sums 7 versus 8 give perimeters 14 versus 16. Positivity excludes zero/negative-side degeneracies; no equation solving or squaring occurs, so no lost or extraneous solutions arise. HTML geometry: scene bounds [-1,6,-1,4] map to clip x=170..590, y=68..368 at scale 420/7=300/5=60 px per unit; A(0,0), B(5,0), C(5,3), D(0,3) map to (230,308), (530,308), (530,128), (230,128), forming an exact 300x180 (5:3) rectangle. The r=6 vertex dots and 4.5 px strokes stay inside the clip; the polygon has the same four corners. Center-square check: internal h1 begins at y=64+(30*1.4+16+2)+56=180 and cover h1 begins lower after eyebrow and gap; title heights place all core titles well before y=1260, so the core title is retained in the simulated y=180..1260 crop without card-edge clipping.

Replace card 1 in both languages with the complete cover card objects supplied as pages en.1 and zh-CN.1, adding a supported figure_scene of the exact 5 cm by 3 cm rectangle (bounds [-1,6,-1,4], points A-D, four accent boundary segments) with a short caption, and removing the extra text-only goal block so the cover stays within the height budget. Keep layout, purpose, eyebrow, title, lead, cue, and takeaway unchanged and apply identically to all three platforms.
Replace the caption in both languages via changes keys en.3.caption and zh-CN.3.caption to describe the region without claiming a rendered fill, while preserving the 5 cm by 3 cm rectangle facts; apply identically to all three platforms.
Preserve the historical review and append verified current hashes with the prior commit.

From the per-image records: every full-resolution card was inspected at full and phone scale. Cards 01-08 share sharp, high-contrast dark-green text on cream with unclipped headers, rules, formulas, and footers. Card 01 shows the green 5-by-3 rectangle with four corner dots, caption, and Compare takeaway; cards 02 and 03 show the same rectangle as boundary and as red-brown outlined interior with P=2(a+b) and S=ab; card 04 shows 5x3 and 4x4 calculations with 15 cm²/16 cm² and a Counterexample takeaway; card 05 shows 3x4 and 2x6 calculations with 14 cm/16 cm perimeters and its counterexample; card 06 shows P=2(5+3)=16 cm and S=5x3=15cm²; card 07 shows the 6-by-4 question with Given/Find blocks and no diagram or answer formula; card 08 shows 20 cm and 24 cm² with the Check answers takeaway. Superscripts and CJK glyphs render fully in all editions. English footers and Chinese footers match their platforms, with counters 01/08 through 08/08. Card 06/08 letters '15cm²' and '24cm²' use tight spacing before the unit but remain legible and mathematically unambiguous. Preview sheets 0 and 6 for each edition confirm the same layouts at phone/thumbnail scales without corroborated standalone defects; their tiny thumbnail glyphs and sheet edges are review-aid artifacts. Gallery fig-01 shows a thick green-outlined rectangle with '5' centered above and rotated '3' at left, fully visible and legible; it is not referenced by any card and is optional archive enrichment.

Human visual review NOT_RUN. Publication unchanged.
