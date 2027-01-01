# Editorial revision: PRI-G03-S2-C06-003

For a rectangle 5 cm by 2 cm, perimeter 14 cm and area 10 cm². Distinguish boundary length and covered surface.

Edition: zh-CN/xiaohongshu

- Content SHA-256: 3ba4ce5657e2efdb45de5bcba234e8509dcc17ed91695cb70cbb3a10aa958429
- HTML SHA-256: 47d290d6a5532e2a74069998c258b1daff69efff1edb8e84c3b79bd04cf510e0
- PNG manifest SHA-256: ad037e306b7d9f995596651a6ca9145c534243cdb9049030a84ae7d4fe07a4fa
- Prior review SHA-256: 77315deb9e8a0a3fc85348360cf165517461d4e253e5871f43615c2122f5db94 (historical only; available in Git)
- Schema, bilingual structure, communication and deterministic browser export: PASS.
- Independent math agent on revised assets: NOT_RUN. Editorial findings above are not human approval.
- Human visual and cross-edition visual review: NOT_RUN.
- Publication remains reviewing; math and visual pending.

## Pi 双语修订记录 · PRI-G03-S2-C06-003 · xhs-zh-cn

- 改动　解除“第3、4页 methods 图组需重画/无 area-grid 预设”的阻塞（既有受支持 area-grid figure_spec 无需重画）：压缩英文第2—4页标题/lead/图注/takeaway 与中文第4页 takeaway 消除 figure svg/FIGCAPTION 溢出：英文第3页标题改为“Rectangle area”、lead“5 cm by 3 cm: 5 per row, 3 rows.”、caption“Length 5 cm, width 3 cm; 1 cm² per square, 15 squares.”、takeaway“Rectangle area = length × width, giving 15 square cm.”；第4页 lead/caption/takeaway 对应压缩；第2页 lead“Unit square is 1 cm²; 4 per row, 3 rows.”、takeaway“Rows times squares per row, or swap factors.”；中文第4页 takeaway“正方形面积：边长 × 边长 = 16 平方厘米。”。同步吸收阅读稿：封面 lead、第2页单位正方形定义、第3页每行5格共3行、第4页边长4 cm 每行4格共4行、第9页 block 标题“先辨认图形 / Check the shape”、第10页 takeaway 完整公式与单位条件；归档阅读稿图（illustrations.json，sha256 2bc51d9b…）。六版重新导出，布局、通信、parity、audit、PNG 清单与 ZIP 校验通过。
- 演算　单位正方形边长1 cm、面积1 cm²。第2页3×4=12（4格一行，3行）。第3页长5 cm、宽3 cm：每行5格、共3行，3×5=15 cm²。第4页边长4 cm：每行4格、共4行，4×4=16 cm²。练习长6 cm、宽4 cm：4×6=24 cm²。计数题长5 cm、宽2 cm：周长(5+2)×2=14 cm，面积5×2=10 cm²；周长用长度单位、面积用平方单位。总结：长方形S=a×b、正方形S=a²，边长均为正且单位统一，结果写平方单位。
- 独立复核　中英文六版结构、数值、公式与 MathML 一致；build(content.json)==note.html，无 reading-edition 残留；tools/verify_repair_topic.py PRI-G03-S2-C06-003 输出 `"ok": true`；DOM 布局、communication、parity、audit、PNG 清单与 ZIP 校验通过；illustrations.json 哈希与 figures/fig-01.png 一致；未改动 publication.json（保持 reviewing）；人工视觉审查 NOT_RUN，现有 PNG 来自 Skill export.py。


## Snowball asset binding · 356e5417737a4242bce0bd832ca760cd

The preceding asset hashes identify historical revision `b551bb7658e81e5c6219939d8bb70d1b3f9c7aa3`. The following digests identify this edition for the current review. Publication and human approval are unchanged.

- Content SHA-256: 633c7841f2d9e6ef89c96f0d9eef79ebb1a9c0a3df12c640c33afbb375eda2ca
- HTML SHA-256: efad9957a822b167b3848bd0d405027f0e38ed621144403c989a3855152ee22d
- PNG manifest SHA-256: 1ccf536abc1b4e0c6beeff1605f2f4271fec3d1cb8f3721b87a456927f16ba6f


## Snowball · PRI-G03-S2-C06-003 · 356e5417737a4242bce0bd832ca760cd

Independently derived the area model from unit-square tiling: a rectangle with positive side lengths a and b has a squares per row and b rows, hence area ab unit squares; commutativity gives ab=ba. Checked every numeric claim: 3×4=12, 5×3=15, 4×4=16, 6×4=24, and for the 5 cm×2 cm rectangle perimeter 2(5+2)=14 cm while area 5×2=10 cm². Unit dimensions are consistent: perimeter/length uses cm, area uses cm²; the condition that side lengths are positive avoids degenerate zero-side cases, and requiring the same length unit prevents invalid direct multiplication across mixed units. Alternative checks: card 5 asks 4×6=? with no visible 24, and card 6 immediately gives 24 cm²; card 7 asks boundary and area without printing 14 or 10, and card 8 immediately gives 14 cm and 10 cm². question_id/answer_to links rect-area-practice-1 and depth-q1 match their following answer cards. Formulas S=a×b and S=a² are correctly labeled in card 10, and card 9's rectangle-including-squares condition is correct.

Replace the English cover card title via changes key en.1.title with 'Rectangle and\nsquare area', preserving the original mathematical meaning (area of rectangles and squares) while forcing a clean two-line semantic break; applied identically to all three English platforms. No Chinese or cards 2-10 changes are needed.
Preserve the historical review and append verified current hashes with the prior commit.

Visual evidence comes from the 73 supplied split image passes. Page 01 across all six editions renders clean headers, kicker/eyebrow, the two-line cover title, lead, 'Start with the grid'/'先看小格' block, Goal/本课目标 and full footer/counter; the English title displays as 'Rectangle and' / 'square area' with no mid-word split, clipping, or overlap. Pages 02–04 across all platforms show the stated grids and matching labels: 4-column×3-row (12 cells) with 3×4=12; 5-column×3-row (15 cells) with 3×5=15; 4-column×4-row (16 cells) with 4×4=16; captions and formula bands are consistent and fully legible. Page 05 shows a 6-column×4-row (24-cell) grid with '4 × 6 = ?' and no printed answer; the Chinese WeChat/Xiaohongshu wrap of '米。'/'厘米。' is complete and unclipped. Page 06 shows the two-line answer title as applicable, body 4×6=24, centered '4cm × 6cm = 24cm²' with visible superscript, Check section, and Check answer/核对答案 takeaway without collision. Page 07 is intentionally sparse with the perimeter/area question, dashed divider, Try it/独立试做 cue, blank lower body, and full footer 07/10. Page 08 shows '(5+2)×2=14 cm' and '5×2=10 cm²' in the formula box, visible superscripts, Check/检查 note, and footer 08/10. Page 09 shows the two condition sections and Check/自查 block without collision. Page 10 shows Rectangle/长方形 S=a×b and Square/正方形 S=a² with Recall/记公式 text and footer 10/10. All six page-specific footer accounts and counters are correctly rendered and legible; high contrast, no text collisions, clipping, or garbled glyphs were recorded. Preview sheets are orientation aids only and are consistent with the full-resolution records. The gallery-only fig-01.png shows a centered 5-column×3-row grid (15 cells) with '5×3=15', matching its alt text; it is unreferenced by any card/note.html and is optional archive enrichment.

Human visual review NOT_RUN. Publication unchanged.
