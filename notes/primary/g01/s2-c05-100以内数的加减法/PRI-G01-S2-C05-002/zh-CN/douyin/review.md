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


## Snowball asset binding · 15e018d5cd294e2ea5e056d6f40efb9e

The preceding asset hashes identify historical revision `910cb28d7c88cdf06fceb155bfd6adb4ce06efbc`. The following digests identify this edition for the current review. Publication and human approval are unchanged.

- Content SHA-256: 76a4b5c033e682bcf5029c404eb252ac16c242c305a537a009f5bb0076fe1280
- HTML SHA-256: 84af72478b8fc07f3685780e885722f63bc425ee68b074e80c49058fab2ee345
- PNG manifest SHA-256: 40c3059f699cb81bd48d9efe1ff2d0aee84139092fc4ff23524bdd7f88479afa


## Snowball · PRI-G01-S2-C05-002 · 15e018d5cd294e2ea5e056d6f40efb9e

Independent arithmetic: 52=5·10+2=4·10+12; since 2<7, regroup and compute 12−7=5, 4−2=2, hence 52−27=25; inverse check 25+27=52. For the practice problem, 43=4·10+3=3·10+13; since 3<8, 13−8=5 and the tens step is 4−1−1=2 (equivalently 3−1=2), hence 43−18=25; check 25+18=43. Boundary tests within the stated two-digit, minuend>=subtrahend domain: no borrowing when ones are sufficient, e.g. 47−27=20 and 56−23=33; borrowing with a zero ones digit, e.g. 30−11=19; equality 43−43=0 needs no borrowing; negative results such as 27−52=−25 are explicitly outside the stated scope. No continuous-domain, equality-case, unit, or geometric issues apply. Card 3's HTML MathML table has exactly three rows (4,12; −2,7; =2,5) with top row 4 tens+12 ones=52, so there is no extra unstruck 5,2 minuend. Gallery fig-01 shows 10 unit squares for 1 ten and 10 unit squares for 10 ones, matching one ten=ten ones.

Replace card 3 formula with a three-row table containing only the regrouped minuend row: [blank,4,12] / [−,2,7] / [＝,2,5], preserving title, lead, block, cue, takeaway, layout, purpose and card count in both languages.
Preserve the historical review and append verified current hashes with the prior commit.

From the supplied per-image split-pass records (not direct pixel inspection by me): all 36 full-resolution cards are reported as sharp, unclipped, high-contrast dark-green on cream with complete headers, titles, formulas, footers, and counters. Card-by-card: 01 shows 'Ones too small?'/'个位不够减？', the borrowing rule, and a large lower blank gap (manifest maxGap 357 EN, 449 ZH) without collision or crop; 02 shows '2<7' inside the rounded panel, the 52 regrouping sentence, and 12−7=5; 03 shows 'Example: 52−27' with three aligned rows 4 12 / −2 7 / =2 5 and 52−27=25, with no extra 5,2 row; 04 shows 'Try it yourself', 43−18=?, the ones-comparison prompt, and an intentional blank workspace; 05 shows Answer 25, 13−8=5, 4−1−1=2 and the step-check sentence; 06 shows 25+18=43, the borrowing condition, and the addition check. English headers wrap 'Borrowing' onto a second line; Chinese headers stay on one line; neither case clips text. All visible footers and counters match the HTML. Six composite preview sheets show the six cards plus smaller phone-size previews with legible titles/counters/footers; downscaled sheet glyphs/edges are not treated as candidate defects. Gallery fig-01 has the vertical 10-square rod labelled 1, arrow, and 2x5 array of 10 squares labelled 10, clear and unclipped. CSS geometry is consistent: 1080x1440 card, 64/84/56px padding, overflow hidden, non-cover heading start around y≈180–222 and cover heading lower, inside the center-square y=180..1260 title check; manifests report errors=[] on all 36 pages. CSS colors on paper #F7F5E8 compute to about 9.8:1 (ink), 5.7:1 (muted), 5.3:1 (accent), and 5.6:1 (secondary), all above 4.5:1. Records 18–19 transcribe the XHS footer as '初高中文数学', but candidate note.html lines 98–99 contain exact '初高中数学' on cards 5–6 and the other XHS records read '初高中数学', so this is transcription variance, not a candidate text defect. Record 34's note about no standalone WeChat card in that batch is bookkeeping; full-resolution WeChat cards 01–06 are present in records 7–12 and the WeChat manifest.

Human visual review NOT_RUN. Publication unchanged.
