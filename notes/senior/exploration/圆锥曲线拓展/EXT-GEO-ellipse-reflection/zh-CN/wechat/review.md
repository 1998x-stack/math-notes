# Automated bilingual bundle review (human approval NOT_RUN)

Topic: EXT-GEO-ellipse-reflection

Edition: wechat-zh-cn

Fingerprint: 99125b08dc86ca697f27f667f1d25887b98fa1f8e903aeb4da055a54c174969b

Bilingual bundle hash: 99b56946ad4db0d304d35bcf02463441b625a2c860b522bb31383b29328886f3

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
    "Page 2: PF1+PF2=2a and the non-collinearity condition are consistent with a>b>0 and c²=a²−b²; both languages state the same restriction.",
    "Page 3: For P=(3,12/5) on x²/25+y²/9=1, PF1=37/5 and PF2=13/5; u1+u2=(-270/481,-600/481)=-(2250/481)(3/25,4/15), so u1+u2 is collinear with the normal n and the normal line bisects ∠F1PF2. At the top vertex the check also holds: u1+u2=(0,-6/5), n=(0,1/3).",
    "Page 4: F1(-4,0), P(0,3), F2(4,0) gives PF1=PF2=5; tangent y=3, normal vertical; incident direction (4,3) and reflected direction (4,-3) satisfy the reflection law, and 5+5=10=2a.",
    "Pages 5–6: P=(3,12/5) satisfies 9/25+16/25=1; n=(3/25,4/15); normal slope (4/15)/(3/25)=20/9 and tangent slope -9/20, correctly paired by question_id/answer_to.",
    "Both language decks use the same formulas, numeric values, page order, question/answer pairing and final answers; no translation-induced mathematical change was found."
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


## Pi 双语修订记录 · EXT-GEO-ellipse-reflection · wechat-zh-cn

- 改动　独立复核六页：数学结论、例题反射路径、练习与答案均正确，未发现需改公式或结构的错误。实际缺陷在第5页：hint“先写 n；用第二分量除以第一分量”与takeaway“先写 n，再用第二分量除以第一分量”完全重复，属于重复提示；已将中英文takeaway改为说明法向量给出方向、分量比即斜率，保留hint的步骤提示且不泄露数值答案。封面text_only_cover仅表示无配图，封面文字已独立可读，本阶段不新增图。
- 演算　核验：椭圆x²/25+y²/9=1中a=5、b=3、c=4。例P(0,3)：PF₁=PF₂=√(16+9)=5，和为10=2a；切线y=3、法线竖直，方向(4,3)关于切线反射为(4,−3)，路径过F₂，正确。第3页取F₁(−c,0)、F₂(c,0)，PF₁=a+cx/a、PF₂=a−cx/a，u₁+u₂=(−c−x,−y)/(a+cx/a)+(c−x,−y)/(a−cx/a)与(b²x,a²y)同向，故平行于(x/a²,y/b²)=n，法线为角平分线方向。练习P(3,12/5)：9/25+(144/25)/9=1，n=(3/25,(12/5)/9)=(3/25,4/15)，法线斜率=(4/15)/(3/25)=20/9，切线斜率=−9/20，答案正确。
- 另一次模型复核　已逐页核算。第2页给出a&gt;b&gt;0、c²=a²−b²及P不与F₁F₂共线；这保证∠F₁PF₂非退化。第3页取F₁(−c,0)、F₂(c,0)，r₁=a+cx/a、r₂=a−cx/a正确。计算得u₁+u₂=−[2a³b²/(a⁴−c²x²)](x/a²,y/b²)，与法向量n=(x/a²,y/b²)平行，故法线平分∠F₁PF₂。第4页椭圆x²/25+y²/9=1中a=5、b=3、c=4，焦点为(±4,0)；P(0,3)处切线y=3且法线竖直，F₁→P方向(4,3)经水平切线反射为(4,−3)，即P→F₂，且PF₁=PF₂=5、和为10=2a，正确。练习点P(3,12/5)满足9/25+16/25=1；第6页代入n得(3/25,4/15)，法线斜率(4/15)/(3/25)=20/9，切线斜率−9/20，均正确。中英文条件、公式、MathML、术语及结论一致；练习未在前页原样解答，答案页与练习通过question_id对应；阅读稿与gallery_alt为空，未发现需核查的额外讲解或说明数学。无实质缺陷。
- Skill 构建、DOM 边界、PNG 清单及 ZIP 校验通过。人工视觉检查 NOT_RUN。保留 reviewing。


## Pi 双语修订记录 · EXT-GEO-ellipse-reflection · wechat-zh-cn

- 改动　第3页的关键证明块在英文窄屏版（wechat/xiaohongshu/douyin）的 derivation 布局中发生区块子段溢出；该块同时放入两个焦半径分式，列宽不足。将第3页中英文同时改为 concept 布局并把英文 3.1 压缩为同序列的简短表述，保留原公式 MathML、区块顺序、结论与页码；例、练习与答案经独立计算核对，无其他需改文案。
- 演算　取 a=5,b=3,c=4，椭圆 x²/25+y²/9=1。例中 P(0,3) 在椭圆上，F₁(-4,0), F₂(4,0)，PF₁=PF₂=5；F₁→P 方向 (4,3)，经水平切线 y=3 反射为 (4,-3)，恰沿 PF₂ 到 F₂，和为 10=2a。一般地，PF₁=a+cx/a, PF₂=a−cx/a，u₁+u₂ 的 x 分量为 -2xb²/(a PF₁PF₂)，y 分量为 -2ay/(PF₁PF₂)，故 u₁+u₂=[-2ab²/(PF₁PF₂)](x/a²,y/b²) 与 n 平行，法线平分 ∠F₁PF₂。练习 P(3,12/5) 满足 9/25+(144/25)/9=1；n=(3/25,(12/5)/9)=(3/25,4/15)，斜率 (4/15)/(3/25)=20/9，切线斜率 −9/20。
- 另一次模型复核　逐页核算未见实质缺陷。椭圆 x²/a²+y²/b²=1 的梯度方向给出法向量 n=(x/a²,y/b²)，与法线方向一致。取 F₁(-c,0)、F₂(c,0)，则 PF₁=a+cx/a、PF₂=a−cx/a；将 u₁=(F₁−P)/PF₁、u₂=(F₂−P)/PF₂ 相加，可得 u₁+u₂=K(b²x/a²,y)，其中 K&lt;0，而 (b²x/a²,y) 与 n 平行，故法线平分 ∠F₁PF₂。该推导不需要 P 与两焦点共线，排除退化情形合理。例中 a=5、b=3、c=4，F₁(-4,0)、F₂(4,0)、P(0,3) 满足椭圆方程；PF₁=PF₂=5，入射方向 (4,3) 关于水平切线 y=3 反射为 (4,-3)，指向 F₂，且 5+5=10=2a。练习点 P(3,12/5) 满足 9/25+(144/25)/9=1；n=(3/25,(12/5)/9)=(3/25,4/15)，法线斜率 (4/15)/(3/25)=20/9，切线斜率 −9/20，答案正确。中英文条件、公式、结论及 MathML 标签一致；练习未在前页给出原题答案，读数稿未提供额外条件或图集说明可对照。
- Skill 构建、DOM 边界、PNG 清单及 ZIP 校验通过。人工视觉检查 NOT_RUN。保留 reviewing。
