# Automated bilingual bundle review (human approval NOT_RUN)

Topic: SEN-G11-S2-C12-003

Edition: douyin-zh-cn

Fingerprint: 3d51fa7eb1dec63f29f6c27681f80148285dd533502c4181eff5f0ac3fb326b8

Bilingual bundle hash: b1a82a9a1c12219555c2d605cd1004594a403bbd6fa026248f29a955ab1e07c5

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
    7,
    8
  ],
  "issues": [],
  "evidence": [
    "Page 2 zh/en: the definition |PF1|+|PF2|=2a with 2a>2c is correct; the equality case 2a=2c gives the segment F1F2, consistent with the locus definition.",
    "Pages 3-4 zh/en: a=5, b=3 gives c=sqrt(25-9)=4; a>b>0 and a^2=b^2+c^2 are correct, and the figure uses a horizontal major axis with a=5>b=3.",
    "Page 5 zh/en: x^2/25+y^2/9=1 gives a=5, b=3, c=4; foci (±4,0), vertices (±5,0) and (0,±3) are correct.",
    "Pages 6-7 zh/en: foci (0,±4) give c=4; major axis length 10 gives 2a=10, so a=5; b^2=25-16=9; with vertical major axis the standard equation is x^2/9+y^2/25=1, matching the answer page.",
    "Page 8 zh/en: both standard forms x^2/a^2+y^2/b^2=1 and x^2/b^2+y^2/a^2=1 with a>b>0 are correct; the focus axis is determined by the larger denominator.",
    "Translation check: page order, formulas, question_id/answer_to pairing, numerical values, and instructional steps match across zh-CN and en; no mathematical or pedagogical divergence found.",
    "Source scope: the examples and practice are editorial teaching content, not falsely labelled as exam items; the content matches the ellipse definition and standard-equation topic."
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


## Pi 双语修订记录 · SEN-G11-S2-C12-003 · douyin-zh-cn

- 改动　第4页原区块“焦点位置/焦点在长轴上”与第3页要点重复，且全页只给 a²=b²+c² 未说明来源。将中英文第4页第1区块标题与正文改为用焦点、短轴端点、中心构成的直角三角形说明 a 为斜边，从而解释 a²=b²+c² 及 a 最大。
- 演算　由焦点 (c,0)、短轴端点 (0,b) 与中心 (0,0) 构成直角三角形，斜边长为 √(b²+c²)=a，故 a²=b²+c² 且 a 最大。例 x²/25+y²/9=1 中 c²=25−9=16，c=4，焦点 (±4,0)，顶点 (±5,0)、(0,±3)。练习焦点 (0,±4)、长轴长 10 得 a=5、c=4、b²=25−16=9，方程为 x²/9+y²/25=1。
- 另一次模型复核　逐页复核：第2页定义式 |PF₁|+|PF₂|=2a，条件 2a&gt;|F₁F₂|=2c 正确；当 2a=2c 时轨迹确为线段 F₁F₂（不含椭圆），边界说明成立。第3页仅核对图示数学参数：figure_spec 为 a=5、b=3，由 a²=b²+c² 得 c²=25−9=16、c=4，与 caption 一致；未据此确认像素或实际几何图形。第4页 a²=b²+c² 正确，新增的“焦点、短轴端点与中心构成直角三角形，直角边 b、c，斜边 a”推导无误；原稿“焦点在长轴上”虽被替换，但第3页 lead 与 takeaway 仍保留“焦点在长轴/长轴上”，关键条件未遗失。第5页例 x²/25+y²/9=1：a²=25、b²=9，c²=25−9=16、c=4，焦点(±4,0)，顶点(±5,0)、(0,±3)，均正确。第6页练习给出焦点(0,±4)、长轴长10，焦点在 y 轴，所以 a=5、c=4、b²=25−16=9，标准方程应为 x²/9+y²/25=1；第7页答案及“a=5、b²=9、a² 放在 y² 下方”的过程正确，且答案在练习页之后，不存在前页原样解答。第8页两种标准形式及 a&gt;b&gt;0 条件正确。中英文公式、条件、数值结论与术语一致，MathML 结构与分式、平方、下标表达均能对应上述数学内容；未发现需换题、重画或补充关键推理的实质缺陷。
- Skill 构建、DOM 边界、PNG 清单及 ZIP 校验通过。人工视觉检查 NOT_RUN。保留 reviewing。
