# Editorial revision: PRI-G02-S2-C06-002

Use age-appropriate axis-free congruent shapes, corresponding segments and a fixed rotation centre; no coordinate transformation formula.

Edition: zh-CN/xiaohongshu

- Content SHA-256: cc0c06fe92ec5525c0cccbb089cf86b9cfa36a425b84cd1405d86d8375161608
- HTML SHA-256: 5da790a45bb41773a474a1b267e780630301a0f43e7826111ee835b0628f44f4
- PNG manifest SHA-256: 21ac2d07093d06a67ad608b91f235419df49e48ebe43a36b2dfcf8107f1de7df
- Prior review SHA-256: fde4095c586d12019ae4746f8f9143be11a3a6a7aedc5c3ce44aded02051564d (historical only; available in Git)
- Schema, bilingual structure, communication and deterministic browser export: PASS.
- Independent math agent on revised assets: NOT_RUN. Editorial findings above are not human approval.
- Human visual and cross-edition visual review: NOT_RUN.
- Publication remains reviewing; math and visual pending.


## Pi 双语修订记录 · PRI-G02-S2-C06-002 · xhs-zh-cn

- 改动　第1页判断问句“绕点或轴”漏掉“固定”这一必要条件；第5页练习A只说“直上直下”，未说明不转动，B的“绕中心”未说明中心固定；第6页答案反馈把转动主体写成“风车”而不是“风车叶片”，且漏“固定中心”。据旋转图与网页稿补足这些条件，并把反馈改为“风车叶片绕固定中心转动”，中英文同步；未改图、公式、区块数或页数。
- 演算　平移：A0(0,0)、A1(2,0)、A2(0,2) 到 B0(4,0)、B1(6,0)、B2(4,2)，三点位移均为(4,0)，边长2、2、2√2不变，朝向不变。旋转：绕O(0,0)逆时针90°，(x,y)→(-y,x)，A1(3,0)→B1(0,3)，A2(0,2)→B2(-2,0)，边长3、2、√13不变，三角朝向改变，直角标记A1-O-B1为90°。练习：电梯竖直直上直下且不转动→平移；风车叶片绕固定中心转动→旋转；A平移、B旋转，与答案页一致。
- 另一次模型复核　已独立核算：平移图中 A 三角形顶点为 (0,0)、(2,0)、(0,2)，B 三角形对应顶点为 (4,0)、(6,0)、(4,2)，均沿 x 轴正方向平移 4 个单位，对应边及朝向不变，引导线 A1→B1、A2→B2 均水平且等长，均在边界 [-1,7]×[-1,3] 内。旋转图中 (3,0) 绕原点逆时针旋转 90° 得 (0,3)，(0,2) 得 (-2,0)，原点固定；两三角形直角边均为 3 和 2，故全等、形状大小不变，A1-O-B1 的直角标记与 90° 旋转一致，均在边界 [-3,4]×[-1,4] 内。中英文卡片、阅读稿和 gallery_alt 的数学说明一致：平移保持方向与朝向，旋转绕固定点或轴且这里具体为逆时针 90°；阅读稿中的“向右平移 4 单位”“逆时针 90°”“旋转后朝向通常改变”等讲解未改变结论，关键判断依据仍能从卡片文字和图示读到。练习 A 电梯为竖直直线移动且不转动，故为平移；B 风车叶片绕固定中心转动，故为旋转；前页例题仅使用推拉窗和钟表，未原样解答该练习，答案页给出了对应理由。术语、适用条件和中英文结论一致，本题不涉及数值单位或 MathML。
- Skill 构建、DOM 边界、PNG 清单及 ZIP 校验通过。人工视觉检查 NOT_RUN。保留 reviewing。
