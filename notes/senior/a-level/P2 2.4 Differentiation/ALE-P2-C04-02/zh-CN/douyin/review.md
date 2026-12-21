# Automated bilingual bundle review (human approval NOT_RUN)

Topic: ALE-P2-C04-02

Edition: douyin-zh-cn

Fingerprint: fb0710a077e0f6a7c6bf05f295e91f303f16ca5413a9f31c4755412b446f7ca8

Bilingual bundle hash: b80d689353a6ba4f29df7338a57b86d6a5bdeaede4d9eca54085f5ff1b356ced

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
    "Deck-level: both language decks contain the same 8 cards, layouts, purposes, formulas, question_id/answer_to pairing, and no figure fields. The content stays within A-Level differentiation scope and does not claim official Cambridge 9709 verification or real exam provenance.",
    "Page 1: cover is mathematical-claim-free; Chinese and English both identify the product/quotient structure decision and rule selection, with no unsupported promise.",
    "Page 2: product rule (uv)'=u'v+uv' is correct for differentiable u and v; the warning that (uv)' is not u'v' is correct. Chinese and English explanations are equivalent.",
    "Page 3: quotient rule (u/v)'=(u'v−uv')/v² with v≠0 is correct; numerator order and nonzero-denominator condition are preserved in both languages.",
    "Page 4: for y=(2x+1)/(x−1), x≠1, u'=2 and v'=1; numerator 2(x−1)−(2x+1)=2x−2−2x−1 matches the displayed step in both decks.",
    "Page 5: the numerator simplifies to −3, so y'=−3/(x−1)² with x≠1; this matches independent differentiation and preserves the original domain restriction in both languages.",
    "Page 6: practice f(x)=(x²+1)(x−2) is undisclosed as an answer, has a unique question_id, and both languages specify using the product rule and simplifying.",
    "Page 7: f'(x)=2x(x−2)+(x²+1)=3x²−4x+1 is correct; answer_to matches page 6, and the Chinese and English steps are mathematically equivalent.",
    "Page 8: summary restates both rules correctly, including v≠0 for the quotient; the Chinese and English recap text and formulas are equivalent."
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


## Pi 双语修订记录 · ALE-P2-C04-02 · douyin-zh-cn

- 改动　第1页英文封面 lead、提示与 takeaway 偏长，压缩中英文并保留“先看结构、再查分母”的流程；第2页“先对 u 求导，再对 v 求导”易被读成先后操作，改为说明每一项只对一个因子求导，易错点改为直接警示；第3页把冗余的分母条件压缩为 v² 与原商式 v≠0，并缩短 takeaway；第4页补充“减去整个 uv′”以解释 −2−1 的负号来源。原图、公式、MathML、练习与答案均未改动。
- 演算　商例：u=2x+1，v=x−1，u′=2，v′=1，u′v−uv′=2(x−1)−(2x+1)=2x−2−2x−1=−3，故 y′=−3/(x−1)²；原式在 x=1 无定义。改写 y=2+3/(x−1) 后求导同为 −3/(x−1)²，x=0 时导数为 −3，与展开式一致。练习：f=(x²+1)(x−2)=x³−2x²+x−2，f′=2x(x−2)+(x²+1)=3x²−4x+1；x=0 时两边均为 1。反例：x·x² 的导数为 3x²，而导数相乘为 2x，说明乘积法则两项不可少；商例 (x+1)/x=1+1/x 的导数为 −1/x²（x≠0），可核验分子顺序。
- 另一次模型复核　已逐页复核中英文与 MathML。乘积法则 (uv)′=u′v+uv′、商法则 (u/v)′=(u′v−uv′)/v²（v≠0）表述正确，分子顺序、分母平方及适用条件一致；中英文术语和结论对应。例题 y=(2x+1)/(x−1)，u′=2、v′=1，故分子 u′v−uv′=2(x−1)−(2x+1)=2x−2−2x−1=−3，得到 y′=−3/(x−1)²，且 x≠1；代入 x=0 得 −3，与公式一致，x=1 为排除的边界。练习 f(x)=(x²+1)(x−2)，乘积法则给出 f′(x)=2x(x−2)+(x²+1)=3x²−4x+1；展开原式 f(x)=x³−2x²+x−2 后求导同样得 3x²−4x+1，答案页步骤、公式及 question_id/answer_to 对应正确；多项式无额外定义域限制，代入 x=2 得 f′(2)=5，亦与原乘积计算 2·2·0+5·1=5 一致。速查页公式与正文一致。所有 MathML 标签配对、结构有效；无图形参数或单位需核对。
- Skill 构建、DOM 边界、PNG 清单及 ZIP 校验通过。人工视觉检查 NOT_RUN。保留 reviewing。
