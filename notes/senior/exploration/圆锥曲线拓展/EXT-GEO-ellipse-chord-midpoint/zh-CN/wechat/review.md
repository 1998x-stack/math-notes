# Automated bilingual bundle review (human approval NOT_RUN)

Topic: EXT-GEO-ellipse-chord-midpoint

Edition: wechat-zh-cn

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


## Pi 双语修订记录 · EXT-GEO-ellipse-chord-midpoint · wechat-zh-cn

- 改动　英文第 3 页 comparison 在 wechat、xiaohongshu、douyin 均报 block child overflow: P；该页 3.1 正文是较长段落，故仅压缩英文 3.1.text，不改条件、运算符序列或中文对应页。
- 演算　由 A=M+v、B=M−v 在椭圆上相减得 (2x0 dx)/a²+(2y0 dy)/b²=0，即 x0 dx/a²+y0 dy/b²=0；当 M≠O 且 y0≠0 时得 k=dy/dx=−b²x0/(a²y0)。例题 x²/16+y²/9=1、M=(2,3/2) 代入得 k=−9·2/(16·3/2)=−3/4，且端点 (0,3)、(4,0) 确在椭圆上、中点为 (2,3/2)。练习 x²/25+y²/16=1、M=(3,2) 满足 M≠O 且 y0≠0，代入得 k=−16·3/(25·2)=−24/25；点 M 在椭圆内，弦存在。
- 另一次模型复核　点差推导正确：将 A=M+(dx,dy)/2、B=M−(dx,dy)/2 代入椭圆方程后，两式相减得 2x0dx/a²+2y0dy/b²=0，约去 2 即得卡片所给线性关系。斜率例外条件正确：当 M=O 时该式为 0=0，任意非零方向都可，但斜率并不唯一；当 M≠O 且 y0=0 时 x0≠0，此式迫使 dx=0，因此弦竖直。例题中 M=(2,3/2) 满足 4/16+(9/4)/9=1/2&lt;1，确实位于可形成弦的椭圆内部；所给公式给出 k=−9·2/(16·3/2)=−3/4，并且端点 (0,3)、(4,0) 均在椭圆上，其中点为 (2,3/2)，核算一致。练习题中 M=(3,2) 满足 9/25+4/16=61/100&lt;1，并且 M≠O、y0=2≠0，故 k=−16·3/(25·2)=−48/50=−24/25，最简分数及条件均正确。该题没有在前页照原样解答，答案页的代入与条件回看相符。中英文的参数、公式、例外和结论一致，MathML 表达式结构完整；阅读稿及 gallery_alt 没有额外数学条件可遗失，未发现实质缺陷。
- Skill 构建、DOM 边界、PNG 清单及 ZIP 校验通过。人工视觉检查 NOT_RUN。保留 reviewing。
