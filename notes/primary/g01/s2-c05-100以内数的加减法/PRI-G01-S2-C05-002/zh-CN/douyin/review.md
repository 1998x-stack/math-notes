# Editorial revision: PRI-G01-S2-C05-002

Original 52−27 table aligned but does not show regrouped place values. Add a row showing 4 tens and 12 ones above the unchanged original operands; clarify the row represents the same value. Restrict goal to two-digit minuends and subtrahends and retain inverse check.

Edition: zh-CN/douyin

- Content SHA-256: 4955c551bec83e9c16ce9ec43064a9c58d7dc7443abeb8187a640dabf8d47226
- HTML SHA-256: 2cd11f1c921d0a23478804a0bb0191e18b3714ecb7da97d53becaf5ac7bb64a4
- PNG manifest SHA-256: e8b5e10811b0f6e70c9cddff06ccc8fe92fec9e5e93b6d6fe3d4abb3a0b04755
- Prior review SHA-256: 9e1234015e90336b444e27b3287f9ac8552d33a5ee284ea0aab6cac68f38cec3 (historical only; available in Git)
- Schema, bilingual structure, communication and deterministic browser export: PASS.
- Independent math agent on revised assets: NOT_RUN. Editorial findings above are not human approval.
- Human visual and cross-edition visual review: NOT_RUN.
- Publication remains reviewing; math and visual pending.


## Pi 双语修订记录 · PRI-G01-S2-C05-002 · douyin-zh-cn

- 改动　第3页源稿计算‘12−7=5；5−1−2=2’与竖式顶行4个十和12个一不衔接，也未说明十位与个位结果合成25；改用阅读稿更清楚的‘先算12−7=5，再算4−2=2，合起来是25’并同步英文。第5页答案提示‘十位少了1个十’与‘4−1−1=2’两次减1不符，改为‘十位退1后，再减1个十’，英文同步为borrow 1 ten, then subtract 1 ten。
- 演算　独立计算52−27：52=4个十+12个一，12−7=5，4−2=2，所以52−27=25；验算25+27=52。练习43−18：43=3个十+13个一，13−8=5，3−1=2，所以43−18=25；验算25+18=43。
- 另一次模型复核　核算：52−27中，2&lt;7，52=5个十和2个一=4个十和12个一，故12−7=5，十位4−2=2，得25；验算25+27=52。练习43−18中，3&lt;8，43=3个十和13个一，故13−8=5，十位4−1−1=2（等价于3−1=2），得25；验算25+18=43。两个例题与练习均满足被减数不小于减数，并只在个位不够减时退位；边界反例不成立：若个位够减则无需借位，若被减数小于减数则超出本课条件。中英文的题目、步骤、结论和条件一致；MathML中的数字、运算符、借位后的4与12、答案25及加法验算均正确，竖式数位对应无误。阅读稿独有的“1个十可以拆成10个一，数值不变”及“差加减数等于被减数”检查均正确，关键推理未遗失。gallery_alt的数学说明正确。本材料无单位或几何参数需要核对；未发现实质缺陷。
- Skill 构建、DOM 边界、PNG 清单及 ZIP 校验通过。人工视觉检查 NOT_RUN。保留 reviewing。


## Pi 双语修订记录 · PRI-G01-S2-C05-002 · douyin-zh-cn

- 改动　baseline 无版式、越界、漂移或硬错误；逐页核验数学与英文后，仅第6页第2块文案『用加法检查。』/『Check with addition.』与标题『验算/Check』重复，未说明加法为何能验算。已改为点明和43等于被减数，保留原数字、公式、区块与结构；其余页面无实质缺陷，未改动。
- 演算　独立计算：52−27，个位2&lt;7，退1当10，12−7=5；十位5退1后为4，4−2=2，所以52−27=25。练习43−18，个位3&lt;8，退1，13−8=5；十位4−1−1=2，所以43−18=25。验算25+18=43，与被减数43相同。原有公式与答案均正确。
- 另一次模型复核　核算例题：52=4个十和12个一，12−7=5，4−2=2，所以52−27=25。核算练习：43退位后为3个十和13个一，13−8=5；十位为4−1−1=2，所以43−18=25，加法验算25+18=43。退位只发生在个位不够减时，取个位相等（如56−23）可不退位，规则一致；两题均满足被减数不小于减数。中英文各页的数值、步骤、结论及MathML中的列位内容一致；练习43−18没有在前页原样解答，答案页保留了个位、十位退位的完整关键推理。对照原稿，改动仅是补充“和等于被减数”的验算说明，数学正确。gallery_alt中一个十换算为十个一的说明正确，未据此推断像素或几何。
- Skill 构建、DOM 边界、PNG 清单及 ZIP 校验通过。人工视觉检查 NOT_RUN。保留 reviewing。
