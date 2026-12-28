# Editorial revision: PRI-G01-S2-C06-001

A rotated square remains a square. The comparison rhombus has equal sides but no right angles; exact coordinate polygons are used.

Edition: en/xiaohongshu

- Content SHA-256: 2d72653c5c0150f6ea8b0b6862c8ed4e8ce8cde32d6d014830e3d2908c10b67f
- HTML SHA-256: 4d61c6445403163ccc665272318080ca120f310a2aa495c4d3e8a840f2977758
- PNG manifest SHA-256: ff84050bb942d5eec1148b8701e0a8783109874a4991fc51369edf9b729a3708
- Prior review SHA-256: e2b6646fcc4dc3502e37084c1dd820073a0fa04c08ec26fc2a08629fd2304c87 (historical only; available in Git)
- Schema, bilingual structure, communication and deterministic browser export: PASS.
- Independent math agent on revised assets: NOT_RUN. Editorial findings above are not human approval.
- Human visual and cross-edition visual review: NOT_RUN.
- Publication remains reviewing; math and visual pending.

## Pi 双语修订记录 · PRI-G01-S2-C06-001 · xhs-en

- 改动　解决第4页练习 q1 与第2页概念图同图同序、答案前置的历史异议：将第4、5页图形重排为左上正方形、右上三角形、左下圆、右下长方形（新 figure_scene 坐标全部在 bounds [0,10,0,6] 内），第5页答案 lead 改为“上排：正方形、三角形；下排：圆、长方形。”，与第2页“上排：长方形、正方形；下排：三角形、圆”不同，练习恢复独立性；第4页 lead 补“并数一数边和角”。同时吸收阅读稿并清除漂移：封面 lead“积木藏着什么图形？先看边，再看角。”并加“图 1｜从左到右：长方形、正方形、三角形、圆。”块、归档阅读稿附图（illustrations.json，sha256 2b4aa63e…），消除 text_only_cover；第2页 lead“画在纸上：如课本封面轮廓是长方形。”；第6页 lead“两图都有4条等长边；只凭边长能判断正方形吗？”；第7页 lead“左图四个角都是直角，右图不是；旋转不会改变角。”、takeaway“转动不改变形状。”；第8页 blocks 补“如课本封面的轮廓 / 如正方形贴纸”例子；第9页 lead/takeaway 吸收阅读稿“找一找教室里像这四种平面图形的物体表面。”与“认图形看边和角；转动不改变名称。”。六版重新导出，布局、通信、parity、audit、PNG 清单与 ZIP 校验通过。
- 演算　形状与坐标：正方形顶点 (1,4.2)、(2.4,4.2)、(2.4,5.6)、(1,5.6)，四边均为 1.4，四角 90°；三角形底 (5.5,4.2) 到 (8.0,4.2) 长 2.5，顶点 (6.75,5.9)，3条边 3个角；圆圆心 (2.0,1.9)、半径 1.1；长方形 (5.5,0.8)、(9.5,0.8)、(9.5,2.0)、(5.5,2.0)，长 4、宽 1.2、4个直角。第3页正方体棱长 1.5，描面得 1.5×1.5 正方形。第6—7页 depth-q1：左图菱形四边 √[(1)²+(1)²]=√2，相邻边向量 (1,1) 与 (1,−1) 点积 1−1=0，故为正方形；右图四边 √[(2)²+(1)²]=√5，相邻边向量 (2,1) 与 (2,−1) 点积 4−1=3≠0，不是正方形；左图确实是正方形，且旋转不改变角度与形状。第8页长方形/正方形定义与例子、第9页生活实例（课本封面长方形、钟面圆）均正确。
- 独立复核　中英文六版结构、数值、图形坐标/约束与文本一致；build(content.json)==note.html，无 reading-edition 残留；tools/verify_repair_topic.py PRI-G01-S2-C06-001 输出 `"ok": true`；DOM 布局、communication、parity、audit（无 text_only_cover）、PNG 清单与 ZIP 校验通过；illustrations.json 哈希与 figures/fig-01.png 一致；未改动 publication.json（保持 reviewing）；人工视觉审查 NOT_RUN，现有 PNG 来自 Skill export.py。
