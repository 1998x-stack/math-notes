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
