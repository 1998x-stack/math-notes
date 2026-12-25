# Editorial revision: PRI-G02-S1-C05-001

Facing south, body-left is east. A north-reference map rotated to east-up has south on the right. Map orientation differs from body orientation.

Edition: zh-CN/wechat

- Content SHA-256: e95df0965afd3154317e8c3a04161ffb2fa99b4a401931c96b5668a3623c2e30
- HTML SHA-256: d3fefafb2f33bac43e96b217fc7670960179e35a964ef17ba6215604f1227c4f
- PNG manifest SHA-256: 04c7427879d8134b11a1e2bbc20dfeb6933d17c5615d9ac3af6fdd0e41f48c6f
- Prior review SHA-256: 0461d33473ae7199a92cd0add6f164ef4591c263d3d45619241f325f3b8a224b (historical only; available in Git)
- Schema, bilingual structure, communication and deterministic browser export: PASS.
- Independent math agent on revised assets: NOT_RUN. Editorial findings above are not human approval.
- Human visual and cross-edition visual review: NOT_RUN.
- Publication remains reviewing; math and visual pending.


## Pi 双语修订记录 · PRI-G02-S1-C05-001 · wechat-zh-cn

- 改动　第3页把“地图左边是西”写成无条件结论，与第6页“地图上方是东”的设定冲突；中英文导语和总结均补上“上北/north-up”条件。第7页中文“地图上东时”省略“方”，易生歧义，补为“地图上方是东时”。第1页源稿导语过简，而网页稿已有区分身体朝向与地图方向标的有价值设问；提炼为较短中英文导语，中文仅增约22字，符合第1页23字预算，英文约增14.3加权字，符合15.4预算，并保留原口诀、例题、练习与答案不泄题。第2、4、5、6页图注、方向十字与练习答案核验无误，未改动。
- 演算　独立核验：面向东时前东后西、左北右南；面向北时右手指东，故第4—5页练习答案为东；面向南时左手指东。标准上北地图顺时针次序为北、东、南、西，因此左西右东；若地图上方改为东，相当于把方向次序顺时针看一格，右方为南，故第6—7页答案正确。上北地图左边才是西；若东在上，左边为北，说明第3页原来说“地图的左边是西”缺少上北条件，与第1页设问及第6页反例不一致。
- 另一次模型复核　核对全部卡片和对照稿后，未发现实质数学缺陷。推导：面向东时，身体左为北、右为南；若地图上北，则地图左为西。面向北时右为东，练习答案正确，且练习题此前没有给出原样解答。面向南时左为东；若地图上方为东，按顺时针顺序东、南、西、北，地图右边为南，答案正确。方向十字参数N(0,3)、E(3,0)、S(0,-3)、W(-3,0)均在[-4,4]范围内，NS与WE互相垂直且相交于O，与图注及中英文说明一致。中英文条件对应；改写稿将原稿笼统的“地图左边是西”明确为“上北地图”，并修正末题“地图上东”为“地图上方是东”，没有偷换原题条件；练习提示和答案卡保留了学生判断所需的朝向或方向标推理。阅读稿中的补充讲解与卡片条件一致，未发现关键条件遗失。无MathML、公式计算或单位需核对；gallery_alt的数学说明与正文一致，但未据此确认实际像素或几何渲染。
- Skill 构建、DOM 边界、PNG 清单及 ZIP 校验通过。人工视觉检查 NOT_RUN。保留 reviewing。


## Pi 双语修订记录 · PRI-G02-S1-C05-001 · wechat-zh-cn

- 改动　第3页中英文 takeaway 把“身体左侧是北”写成无条件结论，而地图一侧保留了“上北”条件，条件不对等，易误记为普遍规律；已补回“面向东”条件。第4页英文 takeaway “Find her right.” 只是重复问题，未给出中文稿“先定北，再找右边”的方法；已改为先定北再找右边，且不泄露答案。第5页英文答案 lead 漏掉“小华面向北”这一条件，并与 takeaway 完全相同；已补回条件并改写总结以消除重复。其余方向判断、地图旋转关系与练习答案核对无误。
- 演算　独立核验：面向东时，前方为东、后方为西；左转90°指向北，右转90°指向南。因此“身体左侧是北”只在面向东时成立，必须保留“面向东”这一条件。练习题面向北，右转90°为东，所以小华右边是东。第6、7页练习中，面向南时左转90°为东；地图上方为东相当于把上北地图逆时针旋转90°，原下方（南）转到右边，所以地图右边是南。原稿方向十字的N上、E右、S下、W左也与上北地图一致。
- 另一次模型复核　逐卡核算未发现实质缺陷。方向十字参数为 N(0,3)、E(3,0)、S(0,-3)、W(-3,0)，N、O、S 共线，W、O、E 共线，且 NS⊥WE，符合上北、右东、下南、左西，英文顺序 north, east, south, west 一致。例题：面向东时前方东、后方西、左手北、右手南；上北地图左边为西，中英文均明确区分身体朝向与地图朝向。练习 q-facing-north-right：面向北伸右手得东，答案“东/east”正确，且此前例题未原样给出该题答案。拓展题：面向南时左手指东；地图上方为东时，地图右方为南（由上方向顺时针转 90°），答案正确，且中英文一致。对照原题，修改仅补强条件与表述，如补充“小明面向东/小华面向北”、明确身体左与地图左的区别，没有遗失独有条件或关键推理；阅读稿为空，无需对照额外讲解。gallery_alt 所述 N 在上、E 在右、S 在下、W 在左与方向十字的数学参数一致；不据此确认像素或实际几何。材料不含 MathML 或带单位的数值计算。
- Skill 构建、DOM 边界、PNG 清单及 ZIP 校验通过。人工视觉检查 NOT_RUN。保留 reviewing。
