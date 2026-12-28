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
