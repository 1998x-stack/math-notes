# Editorial revision: JUN-G08-S1-C19-004

A and B are distinct. P=M is immediate. For P≠M, forward implication follows from SAS with AM=BM, PM common and right angles. Converse uses SSS, then equal adjacent supplementary angles are right angles. This is a proof, not a diagram-based inference.

Edition: zh-CN/wechat

- Content SHA-256: 5bd95d2b21d97532e211405fa203cd8bb3d210633164f89ea85650b134c6c6ba
- HTML SHA-256: 083f459a4d7f760e28c695f607ff6829d3527a69f490c3047928531a79a81a2e
- PNG manifest SHA-256: f1728e718294f02389f6dec3ead1a7824295bf4a9443eafaa43edc77876502e3
- Prior review SHA-256: 765477b322a2f5f8df0724234abedb0ccf070522309518d37a1510c062c9b84c (historical only; available in Git)
- Schema, bilingual structure, communication and deterministic browser export: PASS.
- Independent math agent on revised assets: NOT_RUN. Editorial findings above are not human approval.
- Human visual and cross-edition visual review: NOT_RUN.
- Publication remains reviewing; math and visual pending.


## Pi 双语修订记录 · JUN-G08-S1-C19-004 · wechat-zh-cn

- 改动　第3页公式含 P∈l，但中英文 lead 均未定义 l；补充设 l 为 AB 的垂直平分线，并保持原条件与结论。第8页标题为“性质与判定互逆”，原 lead 只交代 A、B、M，未给出等价结论；吸收旧阅读稿的有效总结，在保留 M 为中点的同时明确 P 在垂直平分线上当且仅当 PA=PB。第1页源稿已明确“垂直平分线上的点”这一条件，旧抖音/微信钩子的缺条件句不在可改源字段；未改公式、单位、图示数值和练习。
- 演算　例题：M为AB中点且PM⊥AB，P在垂直平分线上，所以PB=PA=7，AB=2AM=6。练习：AM=2得AB=4；PM⊥AB于中点，所以P在AB的垂直平分线上，PB=PA=5；且PM=√(5²-2²)=√21，P≠M，条件相容。判定证明：SSS得∠AMP=∠BMP，又A、M、B共线故两角互补，所以均为直角，PM⊥AB。
- 另一次模型复核　核对通过。性质：设M为AB中点且PM⊥AB，则AM=BM，PM公共，∠PMA=∠PMB=90°，由SAS得△PMA≌△PMB，故PA=PB；P=M时PA=PB=AM直接成立。判定：若PA=PB，又AM=BM、PM公共，P≠M时由SSS得△PMA≌△PMB，从而∠PMA=∠PMB；A、M、B共线使两角为邻补角，故各为90°，即PM⊥AB，因此P在AB的垂直平分线上。取坐标A(-4,0)、B(4,0)、M(0,0)、P(0,3)，可得AM=BM=4，PM=3且PM⊥AB，PA=PB=5，与图形对象、等长标记、直角标记及全部约束一致；边界P=M也已被单独说明。例题PA=7、AM=3推出PB=7、AB=6正确；练习PA=5、AM=2满足直角三角形关系PM=√21，推出PB=5、AB=4，且练习数值与前页例题不同、未提前原样解答，答案页保留了“PM是AB的垂直平分线”这一关键理由。中英文条件、结论、MathML及单位一致；总结页加入“当且仅当”并保留A、B不同、M为中点及P=M的边界说明，未遗失原稿独有条件或关键推理。gallery_alt仅含M为中点、PM⊥AB、PA=PB的数学说明，与正文一致，未据此确认像素或几何。
- Skill 构建、DOM 边界、PNG 清单及 ZIP 校验通过。人工视觉检查 NOT_RUN。保留 reviewing。

## Pi 双语修订记录 · JUN-G08-S1-C19-004 · wechat-zh-cn

- 改动　复核仓库状态：队列标签“unresolved review disagreement”已过期——提交 651f41fe86 之后的最终六版内容中，第6页练习 lead 均已恢复关键条件“M 为 AB 中点，PM ⟂ AB，P 在 PM 上；PA=5，AM=2。求 PB 和 AB。/ M is the midpoint of AB, PM ⟂ AB, and P lies on PM; PA=5 and AM=2. Find PB and AB.”，与答案页使用垂直平分线性质一致；本阶段仅补充验证证据，未改动内容。
- 演算　练习：M 为 AB 中点且 PM⊥AB，故直线 PM 是 AB 的垂直平分线；P 在 PM 上 ⇒ P 在 AB 的垂直平分线上 ⇒ PA=PB=5；又 AM=2 ⇒ AB=2AM=4。例题：P 在垂直平分线上、PA=7 ⇒ PB=PA=7；AM=3 ⇒ AB=2AM=6。判定证明：PA=PB、AM=BM、PM 公共，SSS 得 △PAM≌△PBM，故 ∠PMA=∠PMB；两角为邻补角且相等，各为 90°，所以 PM⊥AB。图形参数 A(−4,0)、B(4,0)、M(0,0)、P(0,3) 满足 M 为中点、PM 垂直 AB、PA=PB=5；P=M 时 PA=PB=AM=BM，结论直接成立。
- 独立复核　中英文六版结构、数值、公式与 MathML 一致；build(content.json)==note.html，无 reading-edition 残留；tools/verify_repair_topic.py JUN-G08-S1-C19-004 --allow-noop 输出 `"ok": true`；communication、parity、DOM 布局、audit、PNG 清单与 ZIP 校验通过；illustrations.json 哈希 283988f2… 与 figures/fig-01.png 一致。
- NOT_RUN visual　人工视觉审查未执行，现有 PNG 来自 Skill export.py，视觉验收保持 NOT_RUN。
- 保留 reviewing　publication.json 未改动，生产状态保持 reviewing。
