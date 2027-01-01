# Editorial revision: PRI-G01-S2-C06-003

Two congruent right isosceles triangles with aligned legs and coincident right-angle vertices on opposite sides form a larger right isosceles triangle. The reversed endpoint matching can form a parallelogram.

Edition: zh-CN/xiaohongshu

- Content SHA-256: 64889175f868e2ac93fd1021d31b7ff6c8b59652a7e23f5c27cc62701058615a
- HTML SHA-256: 4cfe41c242aec9ed848627590e42822cf0de840249010564e21c52d0b9b86d1d
- PNG manifest SHA-256: b012104905678f25fab519d51c85b80fb3e03d91f7f3ef93143a5d9025b5d6e8
- Prior review SHA-256: bcc47ff0d63566bfa97056689c315a4a2ac5b854aa28a9e171482fb0ee691d50 (historical only; available in Git)
- Schema, bilingual structure, communication and deterministic browser export: PASS.
- Independent math agent on revised assets: NOT_RUN. Editorial findings above are not human approval.
- Human visual and cross-edition visual review: NOT_RUN.
- Publication remains reviewing; math and visual pending.

## Pi 双语修订记录 · PRI-G01-S2-C06-003 · xhs-zh-cn

- 改动　解决历史异议：第5页 q1 由“拼正方形哪条边相接”（第3页已明示答案）改为短边辨析题“只用短边相接，能拼成正方形吗？”，第6页答案改为“答案：不能 / 只用短边接不成正方形；要拼正方形，须让2块的最长边完全重合、分放两侧。”并更新 takeaway；第7页中文 lead 改为“沿短边相接，让两个直角顶点重合，两块放在拼缝两侧；会得到什么？”，英文改为“Match short edges so the right-angle vertices coincide, with pieces on opposite sides of the join. What shape?”，修正旧英文阅读稿把“直角顶点分处拼缝两侧”的错误表述；第8页 lead 改为“在共同的直角顶点处，两条外边连成直线，外轮廓成为大三角形。”。同时吸收阅读稿并消除漂移：封面 lead/图 1 block（归档附图 illustrations.json，sha256 23950682…，清除 text_only_cover）；第2页 lead 补等腰直角三角形定义；第3页 lead 补“外轮廓就是正方形”；第4页 lead 补“可拼成图中的平行四边形”；第9页 lead/takeaway 补七巧板提示与拼缝条件。六版重新导出，布局、通信、parity、audit、PNG 清单与 ZIP 校验通过。
- 演算　第2页 A(0,0)、B(1.5,0)、C(0,1.5)：AB=AC=1.5 且 AB·AC=0，∠A=90°，BC=1.5√2 为最长边。第3页两块沿最长边 AC 相接、分放两侧，A(0,0)、B(2,0)、C(2,2)、D(0,2) 外框四边均为 2 且四角为直角，是正方形；图参数与此一致。第4页沿短边 BC 相接、直角顶点分处两端（图中外框 A(0,0)、B(1,0)、D(2,1)、C(1,1)），AB∥CD、AC∥BD，且 AB=CD=1、AC=BD=√2，是平行四边形。第5—6页：只沿短边接不能拼成正方形；两块等腰直角三角形拼正方形必须让最长边（斜边）完全重合作为内部拼缝，外框边长等于直角边、四角为直角。第7—8页：短边相接且直角顶点重合、两块位于拼缝两侧（如公共边 A(0,0)-B(1,0)，外框顶点 (1,0)、(0,1)、(0,-1)），共点直角端两条外边连成直线，外轮廓为直角边 √2、斜边 2 的大等腰直角三角形。
- 独立复核　中英文六版结构、数值、图形坐标/约束与文本一致；build(content.json)==note.html，无 reading-edition 残留；tools/verify_repair_topic.py PRI-G01-S2-C06-003 输出 `"ok": true`；DOM 布局、communication、parity、audit（无 text_only_cover）、PNG 清单与 ZIP 校验通过；illustrations.json 哈希与 figures/fig-01.png 一致；未改动 publication.json（保持 reviewing）；人工视觉审查 NOT_RUN，现有 PNG 来自 Skill export.py。


## Snowball asset binding · f57ba03c4f9e4b6da519d000fddd7186

The preceding asset hashes identify historical revision `8d3c576e66577f2d922998b90fa26c2605f1b8f4`. The following digests identify this edition for the current review. Publication and human approval are unchanged.

- Content SHA-256: 5e61b3a48b8a69a3d564d21934377e9831b3cc6dbcf776bab4747d41e030c830
- HTML SHA-256: 61981afc67677c1c06f70d054511b5637bc0abacdb647d1e53241f052e7b639e
- PNG manifest SHA-256: 6f55f6700f3d5b67c34ca1fdb74a3b49284ae06a758cffabf46f585af082f0f0


## Snowball · PRI-G01-S2-C06-003 · f57ba03c4f9e4b6da519d000fddd7186

Let each congruent isosceles right triangle have legs a and hypotenuse a√2. Card 2: A(0,0), B(1.5,0), C(0,1.5) gives AB=AC=1.5, AB·AC=0, BC=1.5√2; the single tick on each leg and the right-angle square at A match the prose. Cards 1/3: A(0,0), B(2,0), C(2,2), D(0,2) with shared diagonal AC gives an outer square of side 2, area 4, equal to two triangles of area 2 each; the square-to-two-triangle decomposition is unique because the internal join must be a square diagonal. Card 4: A(0,0), B(1,0), C(1,1), D(2,1) shares short leg BC; outer vertices A-B-D-C have AB∥CD, AC∥BD, sides 1 and √2, and area 1=0.5+0.5, so it is a parallelogram, not a square. Short-edge joins have two non-degenerate endpoint matchings: right-angle vertices at opposite ends gives the card-4 parallelogram; right-angle vertices coincident on opposite sides gives C(0,1), A(1,0), D(0,-1) with C,O,D collinear, outer legs √2 and hypotenuse 2, hence the larger isosceles right triangle of cards 7-8. Matching right-angle vertices on the same side overlaps/degenerates to one triangle and violates no-overlap. Thus card 5-6 ('no square from short edge only') is correct, and card 7-8's 'larger triangle' is correct. SVG geometry is exact: card 1/3 side 214.286px=2×107.143; card 2 legs 225px=1.5×150; card 4 legs 150px=1×150, with four vertices and shared BC. Card 9's standard tangram has two congruent small isosceles right triangles, consistent with the recap; identical pieces do not make every target, as the short-edge square counterexample shows. Practice/answer links are immediate and unique: q1→card 6, depth-q1→card 8, with no answer named on cards 5 or 7.

Replace card 1 in both languages with complete card objects adding a figure_scene showing the same exact two congruent isosceles right triangles joined along their hypotenuse into the square (A(0,0), B(2,0), C(2,2), D(0,2) with dashed join AC), removing the orphan '图 1'/'Fig. 1' block; supplied as pages en.1 and zh-CN.1.
Replace the English takeaway with 'Match longest edges for a square; identical pieces cannot make every shape.' via changes key en.6.takeaway, applied to all three English platforms.
Preserve the historical review and append verified current hashes with the prior commit.

Per the 67 supplied image-pass records: en/douyin cards 1-9 show the square-diagonal cover, marked right-isosceles triangle, square, short-edge parallelogram, then text-only practice/answer/recap pages; all text is dark green on cream, sharp, high-contrast, uncropped, with no collisions, and every card carries 'Douyin 上海初高中数学直通车 @emptyandbetter' plus 01–09. en/wechat cards 1-9 have the same page-specific diagrams and clean legibility, footer 'WeChat 上海初高中数学直通车 ID: emptyandbetter'; the card-9 'emplyandbetter' transcription is refuted by exact HTML 'emptyandbetter'. en/xiaohongshu cards 1-9 likewise show clean diagrams on 1-4 and legible text-only pages 5-9, footer 'Xiaohongshu 初高中数学 ID: 575281238'; the cards-8/9 '教学' transcription is refuted by HTML '初高中数学'. zh-CN/douyin, zh-CN/wechat and zh-CN/xiaohongshu cards 1-9 repeat the same clean layout with correct Chinese glyphs, high contrast, no clipping or overlap, exact platform footers and 01–09; the zh-CN/douyin card-2 'emptyyandbetter' transcription is refuted by HTML '@emptyandbetter'. Cover titles are 2 lines in English and 1 in Chinese (manifest headlinePx180 18.7/19.3), internal titles/body are legible at phone scale (phoneBodyMin 16), and manifest errors are empty; CSS padding/header/footer geometry leaves margins, so the y=180..1260 core-title simulation is satisfied without relying on cropped headers/footers. Manifest large-gap warnings on pages 2/4 (en) and 2-4 (zh-CN) correspond to intentional whitespace around centered figures, not collisions or overflow. All 12 preview sheets are consistent orientation aids; their downscaled edges/glyphs are not candidate defects. Gallery fig-01.png is an unlabeled clean two-triangles→square diagram, consistent with the alt text and not rendered as an orphan card figure.

Human visual review NOT_RUN. Publication unchanged.


## Snowball asset binding · b52635aec017442e970ef3b094a35de0

The preceding asset hashes identify historical revision `23d38b1b834e1c6c9f4bb802cb76e16989ff1998`. The following digests identify this edition for the current review. Publication and human approval are unchanged.

- Content SHA-256: 5e61b3a48b8a69a3d564d21934377e9831b3cc6dbcf776bab4747d41e030c830
- HTML SHA-256: 97d68ab87ab6247556af05d742a1ebef7afb3f7b243e06d93a80f55427311eaa
- PNG manifest SHA-256: 6f55f6700f3d5b67c34ca1fdb74a3b49284ae06a758cffabf46f585af082f0f0
