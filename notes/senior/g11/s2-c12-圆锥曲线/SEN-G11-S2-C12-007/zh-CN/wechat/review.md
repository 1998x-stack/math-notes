# Automated bilingual bundle review (human approval NOT_RUN)

Topic: SEN-G11-S2-C12-007

Edition: wechat-zh-cn

Fingerprint: c3e809a1bed99b753929c60ff980e094242d23f5c0b2e27cfefe4aa3bacb3393

Bilingual bundle hash: 54dcd0b05361a49643cfe4cb60a4cf927fd5805177cb27b9a08b69028e448eb2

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
    "Page 1: the cover statement PF=d is defined in the lead as PF being the distance from P to the directrix; it introduces no extra mathematical claim beyond the page-2 definition.",
    "Page 2: p>0 and the focus-directrix distance is p; the condition PF=d(P,l) is the standard nondegenerate focus-directrix definition, with F not on the directrix because p>0.",
    "Page 3: y^2=2px gives F(p/2,0) and directrix x=-p/2; y^2=-2px gives F(-p/2,0) and directrix x=p/2. Both retain p>0.",
    "Page 4: x^2=2py gives F(0,p/2) and directrix y=-p/2; x^2=-2py gives F(0,-p/2) and directrix y=p/2. Both retain p>0.",
    "Page 5: y^2=8x gives 2p=8, so p=4; focus F(2,0), directrix x=-2. The check point (2,4) satisfies 4^2=8*2=16 and is distance 4 from both F and x=-2.",
    "Pages 6-7: x^2=-12y gives -12=-2p, so p=6; downward opening gives focus F(0,-3) and directrix y=3. Vertex (0,0) is distance 3 from both, and (6,-3) satisfies 36=36 with distance 6 from both.",
    "The zh-CN and en decks preserve the same p>0 assumption, all four standard forms, the same worked example, the same practice question_id/answer_to pair, and the same arithmetic; no figure or unverified source claim is introduced."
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


## Pi 双语修订记录 · SEN-G11-S2-C12-007 · wechat-zh-cn

- 改动　英文第3页两个对照块、第4页两个对照块、第5页验算块及第7页答案块把准线方程写成裸方程（如 x=−p/2、x=−2、y=3），未像中文那样标明“准线”，与焦点坐标并列时易被误读为另一条件或点；中文无此缺陷。本次仅修改这6个英文字段，补出 Focus/directrix 标签，保留原题、全部数字、坐标、方程及运算符序列。
- 演算　按定义独立推导：设 F=(p/2,0)，准线 l 为 x=−p/2，则 P=(x,y) 满足 √((x−p/2)²+y²)=|x+p/2|，两边平方得 y²=2px，故 p 确为焦点到准线的距离。例题 y²=8x 中 2p=8，p=4，F=(2,0)，准线 x=−2；点 (2,4) 满足 4²=8·2，到 F 距离为 4，到 x=−2 距离为 |2+2|=4。练习 x²=−12y 对照 x²=−2py 得 −12=−2p，p=6，开口向下，F=(0,−3)，准线 y=3；取 (6,−3) 核验，6²=−12(−3)=36，到 F 距离为 6，到 y=3 距离也为 6。未发现数学错误。
- 另一次模型复核　核算定义与四种标准形式：对 y²=2px（p&gt;0），焦点 F(p/2,0)、准线 x=−p/2；抛物线上点 (x,y) 满足 y²=2px，则 √[(x−p/2)²+y²]=√[(x+p/2)²]=|x+p/2|，即到焦点与到准线的距离相等。y²=−2px、x²=2py、x²=−2py 的焦点和准线分别为 (−p/2,0) 与 x=p/2、 (0,p/2) 与 y=−p/2、 (0,−p/2) 与 y=p/2，均与卡片一致。例题 y²=8x 得 2p=8、p=4，焦点 (2,0)、准线 x=−2；点 (2,4) 满足 4²=8×2，到焦点距离为 4，到准线距离为 |2−(−2)|=4，验算正确。练习 x²=−12y 对照 x²=−2py 得 p=6，焦点 (0,−3)、准线 y=3，开口向下；取点 (6,−3) 满足 36=−12×(−3)，到焦点距离为 6，到准线距离为 |−3−3|=6，答案正确且未在前页原样解答。中英文数学内容、MathML 结构、符号、参数和结论一致；中稿相较 original 仅把英文简写展开并补足表述，未改变数学条件或结论；reading 与 gallery_alt 为空，无遗漏独有条件。
- Skill 构建、DOM 边界、PNG 清单及 ZIP 校验通过。人工视觉检查 NOT_RUN。保留 reviewing。


## Pi 双语修订记录 · SEN-G11-S2-C12-007 · wechat-zh-cn

- 改动　第1页封面 takeaway 的逻辑方向写反：等距关系不决定焦点与准线，而是给定焦点、准线后由等距条件定义抛物线。已改为“等距关系定义抛物线。”及英文“The equal-distance relation defines the parabola.”。第5页例题与第6–7页练习经独立计算核验无误。
- 演算　对 y²=2px（p&gt;0），焦点 F=(p/2,0)、准线 l:x=−p/2。由 |PF|=d(P,l) 得 √((x−p/2)²+y²)=|x+p/2|，平方化简为 y²=2px。例题 y²=8x：2p=8 得 p=4，故 F=(2,0)、l:x=−2；点 (2,4) 满足 4²=8·2，且 |PF|=4、到 l 的距离 |2−(−2)|=4。练习 x²=−12y：−2p=−12 得 p=6，p/2=3，开口向下，故 F=(0,−3)、l:y=3；点 (6,−3) 满足 6²=−12·(−3)，且 |PF|=6、到 l 的距离 |−3−3|=6，与答案一致。
- 另一次模型复核　已逐页核算中英文稿及原题：定义中取 p&gt;0，焦点到准线的距离为 p；四种标准式的焦点、准线均正确，例如 y²=2px 的焦点为 (p/2,0)、准线为 x=−p/2，距离恰为 p。例题 y²=8x：2p=8 得 p=4，焦点 (2,0)、准线 x=−2；点 (2,4) 满足 4²=8×2，到焦点距离为 4，到准线距离为 |2−(−2)|=4，验算成立。练习 x²=−12y 未在前页原样解答；按 x²=−2py 得 −12=−2p，p=6，开口向下，焦点 (0,−3)、准线 y=3，答案页推导与结论正确，且保留匹配 −2p、取 p/2 的关键推理。中英文条件、符号、MathML 结构及单位表述一致；原稿与修订稿仅封面 takeaway 措辞由“决定焦点与准线”改为“定义抛物线”，数学含义未丢失。阅读稿及 gallery_alt 无新增数学条件。
- Skill 构建、DOM 边界、PNG 清单及 ZIP 校验通过。人工视觉检查 NOT_RUN。保留 reviewing。
