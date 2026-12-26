# Automated bilingual bundle review (human approval NOT_RUN)

Topic: EXT-GEO-ellipse-chord-midpoint

Edition: douyin-zh-cn

Fingerprint: afeb7d1239025ddbc52756a5bebc6db6996566cfe33bf05a75e292cb8110ec17

Bilingual bundle hash: 5f43d66ad81143ba1cc72cbbed0ff725ce508aa79807b40acff30ac9d028608b

## Independent math agent (both languages)

{
  "verdict": "pass",
  "checked_languages": [
    "zh-CN",
    "en"
  ],
  "checked_pages": [
    1,
    2,
    3,
    4,
    5,
    6
  ],
  "issues": [],
  "evidence": [
    "Page 2 relation verified: substituting A=M+v, B=M−v with v=(dx,dy)/2 into x²/a²+y²/b²=1 and subtracting gives x0·dx/a² + y0·dy/b² = 0.",
    "Page 4 example verified: M=(2,3/2) lies inside x²/16+y²/9=1; k=−(9·2)/(16·3/2)=−3/4. The stated endpoints (0,3) and (4,0) lie on the ellipse, have midpoint (2,3/2), and give slope −3/4.",
    "Pages 5–6 practice verified: M=(3,2) satisfies 9/25+4/16=61/100<1, so it is interior; M≠O and y0=2≠0; k=−(16·3)/(25·2)=−24/25. The answer card gives the same slope and flags the exceptions.",
    "Page 3 exceptions verified: M=O makes the relation 0=0, so central chord direction is unrestricted; M≠O with y0=0 forces dx=0, so the chord is vertical and has no finite slope.",
    "Both zh-CN and en decks contain the same formulas, conditions, example, practice, answer, question_id/answer_to pairing, and exception cases; no figures are used, so there are no diagram-geometry checks to perform."
  ]
}

## Visual review (this edition)

{
  "verdict": "pending",
  "issues": [],
  "evidence": [
    "NOT_RUN: visual review explicitly skipped for production"
  ]
}

## Cross-edition comparison (first edition reviewer)

{
  "verdict": "pending",
  "issues": [],
  "evidence": [
    "NOT_RUN: visual review explicitly skipped for production"
  ]
}

## Limits

Agent review is not human proof or platform testing. Publication review fields remain pending until an editor confirms them.


## Pi 双语修订记录 · EXT-GEO-ellipse-chord-midpoint · douyin-zh-cn

- 改动　英文第 3 页 comparison 在 wechat、xiaohongshu、douyin 均报 block child overflow: P；该页 3.1 正文是较长段落，故仅压缩英文 3.1.text，不改条件、运算符序列或中文对应页。
- 演算　由 A=M+v、B=M−v 在椭圆上相减得 (2x0 dx)/a²+(2y0 dy)/b²=0，即 x0 dx/a²+y0 dy/b²=0；当 M≠O 且 y0≠0 时得 k=dy/dx=−b²x0/(a²y0)。例题 x²/16+y²/9=1、M=(2,3/2) 代入得 k=−9·2/(16·3/2)=−3/4，且端点 (0,3)、(4,0) 确在椭圆上、中点为 (2,3/2)。练习 x²/25+y²/16=1、M=(3,2) 满足 M≠O 且 y0≠0，代入得 k=−16·3/(25·2)=−24/25；点 M 在椭圆内，弦存在。
- 另一次模型复核　点差推导正确：将 A=M+(dx,dy)/2、B=M−(dx,dy)/2 代入椭圆方程后，两式相减得 2x0dx/a²+2y0dy/b²=0，约去 2 即得卡片所给线性关系。斜率例外条件正确：当 M=O 时该式为 0=0，任意非零方向都可，但斜率并不唯一；当 M≠O 且 y0=0 时 x0≠0，此式迫使 dx=0，因此弦竖直。例题中 M=(2,3/2) 满足 4/16+(9/4)/9=1/2&lt;1，确实位于可形成弦的椭圆内部；所给公式给出 k=−9·2/(16·3/2)=−3/4，并且端点 (0,3)、(4,0) 均在椭圆上，其中点为 (2,3/2)，核算一致。练习题中 M=(3,2) 满足 9/25+4/16=61/100&lt;1，并且 M≠O、y0=2≠0，故 k=−16·3/(25·2)=−48/50=−24/25，最简分数及条件均正确。该题没有在前页照原样解答，答案页的代入与条件回看相符。中英文的参数、公式、例外和结论一致，MathML 表达式结构完整；阅读稿及 gallery_alt 没有额外数学条件可遗失，未发现实质缺陷。
- Skill 构建、DOM 边界、PNG 清单及 ZIP 校验通过。人工视觉检查 NOT_RUN。保留 reviewing。


## Pi 双语修订记录 · EXT-GEO-ellipse-chord-midpoint · douyin-zh-cn

- 改动　第2页核心推导块只写“平方项抵消”或“squares cancel”，没有说明相减后还需除以二才能得到所给线性关系，中文表述略过关键因子，英文更未说明所得结果。此次仅修订第2页第2块双语正文，补出相减消平方项后折半这一必要步骤；未改动公式、图示、结构或阅读稿独有内容，并保持短句以避免第2页区块溢出。其余页数学关系、例题与练习经独立核算无缺陷，不改动。
- 演算　设弦端点为 A=M+v、B=M−v，其中 v=(dx,dy)/2≠0。代入椭圆方程后两式相减得 2x0dx/a²+2y0dy/b²=0，除以2即 x0dx/a²+y0dy/b²=0。若 M≠O 且 y0≠0，则 dx 不能为0，否则由关系式得 dy=0，与方向非零矛盾；故 k=dy/dx=−b²x0/(a²y0)。例题：a²=16、b²=9、x0=2、y0=3/2，得 k=−(9·2)/(16·3/2)=−3/4；端点 (0,3)、(4,0) 均在椭圆上，中点为 (2,3/2)，斜率也为 (0−3)/(4−0)=−3/4。练习：M=(3,2) 满足 9/25+4/16=0.61&lt;1，位于椭圆内部，且 M≠O、y0≠0；k=−(16·3)/(25·2)=−48/50=−24/25，与答案页一致。
- 另一次模型复核　已逐页复核。设 A=M+v、B=M−v，v=(dx,dy)/2，且 A、B 均满足椭圆方程 x²/a²+y²/b²=1；两式相减并除以 2，得 x0dx/a²+y0dy/b²=0。当 y0≠0 时，dy/dx=−b²x0/(a²y0)，与卡片斜率式一致；当 M=(0,0) 时，该式恒成立，因此方向不唯一；当 M≠O 且 y0=0 时，必有 dx=0，弦竖直，斜率不存在，例外说明正确。例题中 M=(2,3/2) 位于椭圆 x²/16+y²/9=1 内，代入得 k=−(9×2)/(16×3/2)=−3/4；(0,3)、(4,0) 均在椭圆上且中点为 (2,3/2)，斜率为 −3/4，核对成立。练习中 M=(3,2) 满足 9/25+4/16&lt;1，故存在以该点为中点的弦；代入得 k=−(16×3)/(25×2)=−24/25，已为最简分数，与答案页一致。中英文条件、例外、例题与答案一致；阅读稿新增的“再除以二/halve”与推导相符，未遗失原有条件或讲解。MathML 分式、上下标和表达式结构完整；材料未给图形或 gallery_alt，不涉及图形参数；无单位输出。
- Skill 构建、DOM 边界、PNG 清单及 ZIP 校验通过。人工视觉检查 NOT_RUN。保留 reviewing。


## Pi 双语修订记录 · EXT-GEO-ellipse-chord-midpoint · douyin-zh-cn

- 改动　英文第3页在 wechat、xiaohongshu、douyin 复测中报 block child overflow: P；该页英文 lead、第一块正文与 takeaway 偏长。缩短 en.3.lead、en.3.1.text 和 en.3.takeaway，保留 M=O 时方向任意、M≠O 且 y0=0 时弦竖直等全部条件，未改公式、中文页或练习。
- 演算　设弦端点为 M±(dx,dy)/2，代入椭圆方程后相减得 (2x0dx)/a²+(2y0dy)/b²=0，即 x0dx/a²+y0dy/b²=0；当 y0≠0 时 k=dy/dx=−b²x0/(a²y0)。例：M=(2,3/2)，a²=16，b²=9，得 k=−18/24=−3/4；端点 (0,3)、(4,0) 在椭圆上，中点为 (2,3/2)，斜率为 −3/4。练习：M=(3,2) 在椭圆 x²/25+y²/16=1 内（9/25+4/16=61/100&lt;1），且 y0≠0，所以 k=−16·3/(25·2)=−24/25。
- 另一次模型复核　逐卡复核：设 A=(x₀+h,y₀+m)、B=(x₀−h,y₀−m) 且 h²+m²&gt;0，分别代入椭圆方程后相减，得 2(x₀h/a²+y₀m/b²)=0；取 h=dx/2、m=dy/2，即 x₀dx/a²+y₀dy/b²=0，故第2卡点差法与 MathML 正确。y₀≠0 时 k=dy/dx=−b²x₀/(a²y₀)，条件及公式正确；y₀=0 且 M≠O 时推出 dx=0，弦竖直，斜率不存在；M=O 时关系恒为0，任意非零方向均可成为中心弦方向，例外说明正确。例题椭圆 x²/16+y²/9=1 中 M=(2,3/2) 位于椭圆内（4/16+2.25/9=1/2&lt;1），k=−9·2/(16·3/2)=−3/4；(0,3)、(4,0) 均在椭圆上且其中点为 (2,3/2)，端点核对和斜率正确。练习 M=(3,2) 位于 x²/25+y²/16=1 内（9/25+1/4=61/100&lt;1），M≠O 且 y₀=2≠0，关系式给出 k=−16·3/(25·2)=−24/25，答案及最简分数正确，条件未被偷换；答案卡确为练习解答且练习未被前页原样解答。中英文各卡参数、条件、例外、结论一致；原稿与显示稿一致，数学公式和 MathML 结构未发现缺失或错配；阅读稿与图集说明为空，无独有条件遗失。本题无单位要求，术语“点差法”“中心弦/非中心弦”“竖直”使用不改变数学含义。
- Skill 构建、DOM 边界、PNG 清单及 ZIP 校验通过。人工视觉检查 NOT_RUN。保留 reviewing。
