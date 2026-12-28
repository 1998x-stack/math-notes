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
