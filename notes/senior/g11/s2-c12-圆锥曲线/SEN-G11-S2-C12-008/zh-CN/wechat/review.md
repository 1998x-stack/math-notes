# Automated bilingual bundle review (human approval NOT_RUN)

Topic: SEN-G11-S2-C12-008

Edition: wechat-zh-cn

Fingerprint: e367b0173b1491bb2f24f7bcef786684f656b0a9dec6f377f8f8fd7ebc65c1e6

Bilingual bundle hash: e5a1902f8f099a71f8c34b8826a108e779c3ba28a2ed10b40a28827a693928fa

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
    6,
    7
  ],
  "issues": [],
  "evidence": [
    "Page 2 (both languages): For y²=2px with p>0, focus is (p/2,0) and directrix x=−p/2. |PF|=sqrt((x−p/2)²+y²)=sqrt(x²+px+p²/4)=x+p/2 because x≥0; e=1 is correct.",
    "Page 3: At x=p/2 on y²=2px, y²=p² so y=±p; endpoint separation is 2p, matching the latus rectum formula |AB|=2p.",
    "Page 4: With A,B distinct on the parabola and focus F on segment AB, |AB|=|AF|+|BF|. Substituting |AF|=x₁+p/2 and |BF|=x₂+p/2 gives x₁+x₂+p; the segment condition avoids the one-intersection axis case.",
    "Page 5: y²=12x gives p=6 and F(3,0). A(9,6√3): 108=12·9; B(1,−2√3): 12=12·1. Slopes AF and FB are both √3, and x-order 9>3>1 places F between A and B. Formula gives 9+1+6=16; direct distance sqrt(8²+(8√3)²)=16.",
    "Pages 6–7: y²=8x gives p=4 and F(2,0). A(4,4√2): 32=8·4; B(1,−2√2): 8=8·1. Slopes AF and FB are both 2√2, and x-order 4>2>1 places F between A and B. Formula applies and gives 4+1+4=9; direct distance sqrt(3²+(6√2)²)=9.",
    "Both zh-CN and en decks use the same 7-page sequence, identical MathML formulas and identical numerical answers; the English block/takeaway explicitly retains 'F lies on segment AB', preserving the key focal-chord condition.",
    "No figures are present, so there is no diagram geometry to verify. Source metadata uses the requested immutable GitHub blob URL and makes no fabricated exam-provenance claim."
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


## Pi 双语修订记录 · SEN-G11-S2-C12-008 · wechat-zh-cn

- 改动　第1页封面原先把条件写成“先确认焦点”/“Check the focus”，只提焦点存在而未说明焦点必须在线段 AB 上；若 A、F、B 共线但 F 在线段外，|AB|=||AF|−|BF||，不能把两焦半径直接相加。本次把封面主线、提示与要点改为强调“焦点在弦上”这一充分条件，并替换空泛的“主线/先看主线”提示。第5页求和块使用 x_A、x_B 这类裸露下标写法，已改为横坐标叙述，保留原有点、数值与算式。第6、7页练习与答案经独立计算核验无误，MathML 未改动。
- 演算　对 y²=2px（p&gt;0），F(p/2,0)，准线 x=−p/2，故 |PF|=x+p/2。例 p=6：A(9,6√3) 满足 108=12×9，B(1,−2√3) 满足 12=12×1；AF 与 FB 斜率均为 √3，且 x_B=1&lt;3&lt;9=x_A，故 F 在线段 AB 上，|AF|=9+3=12，|BF|=1+3=4，|AB|=16；直接距离平方为 8²+(8√3)²=256。练习 p=4：A(4,4√2) 满足 32=8×4，B(1,−2√2) 满足 8=8×1；两段斜率均为 2√2，且 1&lt;2&lt;4，故 F 在线段 AB 上，|AF|=6，|BF|=3，|AB|=9；直接距离平方为 3²+(6√2)²=81，焦点弦公式适用，答案 9 正确。
- 另一次模型复核　逐卡核算：对 y²=2px（p&gt;0），焦点 F(p/2,0)、准线 x=−p/2，故抛物线上点 P(x,y) 的焦半径 |PF|=x+p/2；x=p/2 时 y=±p，通径长 2p。若 A、B 为抛物线上不同两点且 F 在线段 AB 上，则 |AB|=|AF|+|FB|=x1+p/2+x2+p/2=x1+x2+p。例题 y²=12x、p=6：A(9,6√3) 满足 108=12×9，B(1,−2√3) 满足 12=12×1；AF、FB 斜率均为 √3，F(3,0) 位于 A、B 之间，故 |AB|=9+1+6=16，与坐标距离 √[(9−1)²+(6√3+2√3)²]=16 一致。练习 y²=8x、p=4：A(4,4√2) 满足 32=8×4，B(1,−2√2) 满足 8=8×1；AF、FB 斜率均为 2√2，F(2,0) 位于 A、B 之间，故 |AB|=4+1+4=9，与坐标距离 √[(4−1)²+(4√2+2√2)²]=9 一致。答案页结论、适用条件与练习一致。中英文条件、公式、斜率和结论相互对应，MathML 表达正确；reading 与 gallery_alt 均为空，无额外图形参数可核。修订稿保留了原稿全部数学条件，并补充了焦点在线段上才能相加的限定；练习未在前页原样解答。
- Skill 构建、DOM 边界、PNG 清单及 ZIP 校验通过。人工视觉检查 NOT_RUN。保留 reviewing。


## Pi 双语修订记录 · SEN-G11-S2-C12-008 · wechat-zh-cn

- 改动　第6页练习提示原只要求检查 A、F、B 共线，未检查 F 在线段 AB 上；第7页答案的条件也只验证斜率，随后直接断言 F 在线段 AB 上。共线不足以保证焦点位于 A、B 之间，而只有 F 在线段 AB 上才能把两焦半径相加。现将第6页提示改为检查 F 是否在线段 AB 上，并在第7页条件中补充 A、B 分居 F 两侧，使答案与所用焦点弦公式的条件一致。
- 演算　对 y²=2px，P(x,y) 到准线 x=−p/2 的距离为 x+p/2，故 |PF|=x+p/2；x=p/2 时 y=±p，通径长 2p。例：A(9,6√3) 满足 108=12×9，B(1,−2√3) 满足 12=12×1，AF、FB 斜率均为 √3，且 9&gt;3&gt;1，故 F(3,0) 在线段 AB 上，|AB|=9+1+6=16。练习：A(4,4√2) 满足 32=8×4，B(1,−2√2) 满足 8=8×1，AF、FB 斜率均为 2√2，且 4&gt;2&gt;1，故 F(2,0) 在线段 AB 上，焦点弦公式适用，|AB|=4+1+4=9；直接距离 √(3²+(6√2)²)=√81=9 亦一致。
- 另一次模型复核　逐项核算无实质缺陷：对 y²=2px（p&gt;0），|PF|=√[(x−p/2)²+y²]=√[(x+p/2)²]=x+p/2，因 x≥0；通径位于 x=p/2，y²=p²，端点纵坐标为 ±p，长度 2p。焦点弦条件为 A、B 不同且在抛物线上且 F 在线段 AB 上，此时 |AB|=|AF|+|BF|=x1+p/2+x2+p/2=x1+x2+p，推导与适用条件一致。例中 y²=12x、p=6、F(3,0)：A(9,6√3) 满足 108=12×9，B(1,−2√3) 满足 12=12×1；AF 与 FB 斜率均为 √3，F 横坐标 3 介于 9 与 1 之间，故 F 在线段 AB 上，|AF|=9+3=12、|BF|=1+3=4，合计 |AB|=16，与直接距离 √[(9−1)²+(6√3+2√3)²]=16 一致。练习中 y²=8x、p=4、F(2,0)：A(4,4√2) 满足 32=8×4，B(1,−2√2) 满足 8=8×1；AF 与 FB 斜率均为 2√2，且 B−F=−(A−F)/2，说明分居 F 两侧、F 在线段 AB 上，故公式适用；|AF|=4+2=6、|BF|=1+2=3，|AB|=9，与直接距离 √[(4−1)²+(4√2+2√2)²]=9 一致。中英文表述、坐标、p 值、斜率、单位与 MathML 均对应；阅读稿在练习提示中明确检查 F 在线段 AB 上，并在答案补充 A、B 分居 F 两侧，正确保留并强化了关键条件，未有条件遗失。练习为独立新数据，前页未原样泄露解答。
- Skill 构建、DOM 边界、PNG 清单及 ZIP 校验通过。人工视觉检查 NOT_RUN。保留 reviewing。
