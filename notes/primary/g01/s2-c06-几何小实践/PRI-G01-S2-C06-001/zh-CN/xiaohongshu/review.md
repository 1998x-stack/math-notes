# Editorial revision: PRI-G01-S2-C06-001

A rotated square remains a square. The comparison rhombus has equal sides but no right angles; exact coordinate polygons are used.

Edition: zh-CN/xiaohongshu

- Content SHA-256: 80d008e20762203d356e2bab76343361ad8290db70e3de3a17cdc8aa5ab8990c
- HTML SHA-256: 9426c8e8a145da0f41e9fc7859db6e225f00ca2249dbc07e269f703062d8ae72
- PNG manifest SHA-256: 546d39630e2885a176b3c6368db1fee14b1d3d3e85283671e8a01dc3c018e1b7
- Prior review SHA-256: 254a8589066bd269d6ec2e19025af552ed9f823c3dcafaf4758d46eddd7b90d3 (historical only; available in Git)
- Schema, bilingual structure, communication and deterministic browser export: PASS.
- Independent math agent on revised assets: NOT_RUN. Editorial findings above are not human approval.
- Human visual and cross-edition visual review: NOT_RUN.
- Publication remains reviewing; math and visual pending.

## Pi 双语修订记录 · PRI-G01-S2-C06-001 · xhs-zh-cn

- 改动　解决第4页练习 q1 与第2页概念图同图同序、答案前置的历史异议：将第4、5页图形重排为左上正方形、右上三角形、左下圆、右下长方形（新 figure_scene 坐标全部在 bounds [0,10,0,6] 内），第5页答案 lead 改为“上排：正方形、三角形；下排：圆、长方形。”，与第2页“上排：长方形、正方形；下排：三角形、圆”不同，练习恢复独立性；第4页 lead 补“并数一数边和角”。同时吸收阅读稿并清除漂移：封面 lead“积木藏着什么图形？先看边，再看角。”并加“图 1｜从左到右：长方形、正方形、三角形、圆。”块、归档阅读稿附图（illustrations.json，sha256 2b4aa63e…），消除 text_only_cover；第2页 lead“画在纸上：如课本封面轮廓是长方形。”；第6页 lead“两图都有4条等长边；只凭边长能判断正方形吗？”；第7页 lead“左图四个角都是直角，右图不是；旋转不会改变角。”、takeaway“转动不改变形状。”；第8页 blocks 补“如课本封面的轮廓 / 如正方形贴纸”例子；第9页 lead/takeaway 吸收阅读稿“找一找教室里像这四种平面图形的物体表面。”与“认图形看边和角；转动不改变名称。”。六版重新导出，布局、通信、parity、audit、PNG 清单与 ZIP 校验通过。
- 演算　形状与坐标：正方形顶点 (1,4.2)、(2.4,4.2)、(2.4,5.6)、(1,5.6)，四边均为 1.4，四角 90°；三角形底 (5.5,4.2) 到 (8.0,4.2) 长 2.5，顶点 (6.75,5.9)，3条边 3个角；圆圆心 (2.0,1.9)、半径 1.1；长方形 (5.5,0.8)、(9.5,0.8)、(9.5,2.0)、(5.5,2.0)，长 4、宽 1.2、4个直角。第3页正方体棱长 1.5，描面得 1.5×1.5 正方形。第6—7页 depth-q1：左图菱形四边 √[(1)²+(1)²]=√2，相邻边向量 (1,1) 与 (1,−1) 点积 1−1=0，故为正方形；右图四边 √[(2)²+(1)²]=√5，相邻边向量 (2,1) 与 (2,−1) 点积 4−1=3≠0，不是正方形；左图确实是正方形，且旋转不改变角度与形状。第8页长方形/正方形定义与例子、第9页生活实例（课本封面长方形、钟面圆）均正确。
- 独立复核　中英文六版结构、数值、图形坐标/约束与文本一致；build(content.json)==note.html，无 reading-edition 残留；tools/verify_repair_topic.py PRI-G01-S2-C06-001 输出 `"ok": true`；DOM 布局、communication、parity、audit（无 text_only_cover）、PNG 清单与 ZIP 校验通过；illustrations.json 哈希与 figures/fig-01.png 一致；未改动 publication.json（保持 reviewing）；人工视觉审查 NOT_RUN，现有 PNG 来自 Skill export.py。


## Snowball asset binding · 723a4d415df74777b5e08773904b40d0

The preceding asset hashes identify historical revision `67bf0754964e995de39001d7936a8d5ca1574dde`. The following digests identify this edition for the current review. Publication and human approval are unchanged.

- Content SHA-256: 2bd9742a085007c3fe7be7b4a6ca2874afebfd0230bcfd6ff4055e2d17c53064
- HTML SHA-256: 1b680ba35487b8f90f0cdcd5eeecb2e44aa9c171d53c8e3f52d34b0f36bc0381
- PNG manifest SHA-256: cbe1303976bb3e25fe194c1caddba6c434d44eb40c98b5c37c0926a07d80bbd0


## Snowball · PRI-G01-S2-C06-001 · 723a4d415df74777b5e08773904b40d0

Exact geometry checks: rectangle/square/triangle/circle have 4/4/3/0 corners and 4/4/3/1 curved boundary; polygon corner dots and the circle's interior center dot are consistent. The card 2 order is rectangle, square / triangle, circle; the card 4-5 order is top-left square, top-right triangle, bottom-left circle, bottom-right rectangle, exactly matching the answer. Coordinates: square side 1.4; rectangle 4 by 1.2; triangle base 2.5 with height 1.7; circle radius 1.1. Card 3 has front face (1,1),(2.5,1),(2.5,2.5),(1,2.5), side 1.5, and depth vector (0.825,0.525), whose projected length is sqrt(0.95625)=0.9779, not 1.5, consistent with the caption. The SVG actually contains seven visible cube vertices and nine visible edges from three faces; it is not a full 12-edge wireframe, but the card makes no such edge count claim. Cards 6-7: left vertices (1,2),(2,3),(3,2),(2,1) give four sides sqrt(2), adjacent dot product (1,1)·(1,-1)=0, hence a square; right vertices (5,2),(7,3),(9,2),(7,1) give four sides sqrt(5), adjacent dot (2,1)·(2,-1)=3, included angle arccos(3/5)=53.130 degrees at acute vertices and 126.870 degrees at obtuse vertices, so it is not a square. Card 8 correctly states the inclusive relation square subset of rectangle. Card 9 says book covers and clock faces are 'often' rectangles/circles, avoiding universal claims. Practice q1 on card 4 is unlabeled and card 5 immediately supplies the names; depth-q1 on card 6 is answered on card 7, with no answer names or square/non-square verdict leaked on the practice text. HTML/CSS also checks: internal h1 starts at y=64+60+56=180, so the central-square simulation y=180..1260 retains the title; manifests report PASS with empty errors and only optical-gap warnings on pages 4, 6 and 7. All six illustrate the same mathematics and source structures. One record omitting '学' from an en/wechat footer is refuted by note.html's exact string 上海初高中数学直通车 and by the adjacent cards/preview sheet. The archived fig-01 PNG is absent from note.html and card references; only illustrations.json lists it, with identical hash 2b4aa63e... across the six editions, so its top-edge line fragment is an optional gallery-asset limitation rather than a card defect.

Replace card 1 with a complete card object adding a figure_scene showing the four shapes left-to-right (rectangle, square, triangle, circle) and removing the orphan '图 1' block; supplied as pages en.1 and zh-CN.1.
Replace card 3 figure_scene with explicit visible-face polygons (front, top, right) built from the same exact projection coordinates and omit the hidden vertex and its edges, retaining the exact 1.5×1.5 traced square and moving the oblique-projection caveat into the caption; supplied as pages en.3 and zh-CN.3.
Preserve the historical review and append verified current hashes with the prior commit.

Visual records from the full-resolution cards, phone-scale repeats and six preview sheets. Across en/douyin, en/wechat and en/xiaohongshu, cards 01-03 show legible titles, four clean outlines with correctly placed dots, and a cube-plus-red-square schematic with caption; card 03's caption is complete and unobstructed. Cards 04-05 show a clean 2x2 square/triangle/circle/rectangle grid; the practice diagram has no names, and the answer names match positions. Cards 06-07 show a compact 45-degree diamond square beside a wider non-square rhombus, with legible vertex dots and clear question/answer text. Cards 08-09 are text-only and collision-free; footer rules, Chinese account glyphs, IDs, and page counters are present. Chinese cards repeat the same observations, with clean wraps such as 圆。 and 长方/形。 and intact descenders; no recorded text cut-off or overlap. Preview sheets en-douyin-0/6, en-wechat-0/6 and en-xiaohongshu-0/6 reproduce the same card content at thumbnail scale; their gutters and blank panels are sheet composition, not card crops. Footers observed are Douyin/WeChat/Xiaohongshu accounts above with correct 01-09 counters; the single en/wechat card-04 record missing 学 is contradicted by exact HTML and all other records. Contrast is consistently strong dark green on cream, including muted captions and small footer text; recorded checks show no card-level clipping, collisions, missing glyphs, or wrong counters. The separate archival fig-01 record shows four unlabeled shapes intact but a thin dark-green line fragment clipped at the top image edge; note.html has no img or fig-01 reference, so this is gallery-only optional enrichment. The only HTML geometry nuance is a 1-SVG-px extension of the triangle-apex guide marker beyond the practice scene clip; the triangle outline, text, and recorded pixels are unaffected.

Human visual review NOT_RUN. Publication unchanged.


## Snowball asset binding · 12f0282467594fb2946f314c8495ae80

The preceding asset hashes identify historical revision `c5fdc02b0975dbffdf56d8b39874efe17e8af6ab`. The following digests identify this edition for the current review. Publication and human approval are unchanged.

- Content SHA-256: a48097a7cbe3949067eb0500efeac89a2ecf21486fff54c7ba35e4a1e24ec43a
- HTML SHA-256: 9d2845d0da710889b0b7a6f7d1a82ce0cd972fe4ad8ef9143ae2914f6fc299a4
- PNG manifest SHA-256: 06178741d747a71c7174c5f4e9368472e74dc839b41a44dce6989315f3d790ab


## Snowball · PRI-G01-S2-C06-001 · 12f0282467594fb2946f314c8495ae80

Recomputed from current content.json and note.html coordinates, not from prior verdicts. Cards 1-2: rectangle 2.2×0.9, square 1.2×1.2, triangle base 1.8 and height 1.3, circle radius 0.7 on the cover; card 2 uses the stated top-row rectangle/square and bottom-row triangle/circle order. Card 3: front face is a 1.5×1.5 square; the oblique depth vector is (0.825,0.525), projected length sqrt(0.95625)=0.97788, not 1.5, and the caption explicitly warns projected lengths are not actual lengths; the three visible faces give 7 mudelled vertices and 9 edges, while the traced square is 1.5×1.5. Cards 4-5: square 1.4×1.4, triangle base 2.5 and current height 1.6, circle radius 1.1, rectangle 4×1.2; the 2×2 order is square/triangle top and circle/rectangle bottom, matching the answer lead. Cards 6-7: left vertices (1,2),(2,3),(3,2),(2,1) give four sides sqrt(2) and adjacent dot product (1,1)·(1,-1)=0, so all angles are 90° and it is a square; right vertices (5,2),(7,3),(9,2),(7,1) give four sides sqrt(5) and adjacent dot product (2,1)·(2,-1)=3, so cos(theta)=3/5 and the angles are arccos(3/5)=53.130° and 126.870°, hence it is a non-square rhombus. Thus equal sides alone are not sufficient and the left shape is indeed the square. Card 8 correctly states the inclusive relation that a square is a special rectangle; card 9 uses the safe hedge 'often'. Boundary checks: every shape and marker extent lies strictly inside its SVG clip rectangle (minimum observed clearance 3 SVG px at the cards 4/5 triangle apex: marker top y=71 versus clip y=68; cards 6/7 top marker y=151 versus clip y=98; rightmost marker x=627 versus clip x=680), with no lost or extraneous solutions. Internal headings start at y=180 and cover headings near y=254, so core titles remain inside the y=180..1260 central-crop simulation.

Replace cards 4 and 5 in both languages with the same complete card objects except changing triangle apex T3 from y=5.9 to y=5.8; supplied as pages en.4, zh-CN.4, en.5 and zh-CN.5 and applied identically to all three platforms. Shape order, names, answer text, base length 2.5 and bounds remain unchanged.
Preserve the historical review and append verified current hashes with the prior commit.

Based only on the 67 supplied split image-only records: 54 full-resolution/phone-scale card PNGs, 12 preview sheets and one gallery figure. Across all six editions, card 01 shows a legible cover title, four clean outlines with correctly placed corner/center dots, and an uncollided Goal block; card 02 has the 2×2 rectangle/square/triangle/circle grid and readable Shape names block; card 03 shows the cube schematic plus red-brown traced square, with complete caption and footer; cards 04-05 show the practice grid with no names and the answer grid/names in matching positions; cards 06-07 show the rotated square and wider rhombus with four vertex dots each and clear question/answer text; cards 08-09 are text-only, legible and collision-free. Chinese full-size cards preserve the same shapes, wraps such as 圆。 and 长方/形。, and intact glyphs. Contrast is consistently strong dark green on cream, including muted captions and footer text; no card-level clipping, overlap, collision, missing glyph, or wrong counter was recorded at full or phone scale. Preview sheets en/zh × Douyin/WeChat/Xiaohongshu at 0/6 reproduce the same content at reduced scales and are treated as orientation aids only. The optional archived fig-01.png shows four unlabeled shapes in the stated left-to-right order and is not referenced by any card HTML. Footer accounts and page indices are legible and consistent on every full-resolution card record.

Human visual review NOT_RUN. Publication unchanged.


## Snowball asset binding · abd4e359e4584017bd2cef953dd23aa2

The preceding asset hashes identify historical revision `626ea001d402732a7889ac63b415a8438442c57e`. The following digests identify this edition for the current review. Publication and human approval are unchanged.

- Content SHA-256: a48097a7cbe3949067eb0500efeac89a2ecf21486fff54c7ba35e4a1e24ec43a
- HTML SHA-256: c3487300fb5171639d84035945a6d58a4f7dfe2c5508f28cdc9608a2c8f0b104
- PNG manifest SHA-256: 06178741d747a71c7174c5f4e9368472e74dc839b41a44dce6989315f3d790ab
