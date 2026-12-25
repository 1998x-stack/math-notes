# Automated bilingual bundle review (human approval NOT_RUN)

Topic: JUN-G07-S1-C09-002

Edition: douyin-zh-cn

Fingerprint: 1e397a5f6aecbab88e3a91219dbb798c42254c53a4b814a881ac119e90850305

Bilingual bundle hash: 32df2fbaad7a40ecbb6430342c04e7db6e66d5ff4193a08b4dc712fa7352d7bd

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
    "p2: 3x²y and −5x²y share letters x,y with exponents 2,1 respectively; differing coefficients 3 and −5 are correctly treated as irrelevant to like-term status.",
    "p3: 3x²y−5x²y=(3−5)x²y=−2x²y; coefficient −2 is correct and x²y is unchanged.",
    "p4: Group 1 4a²b and −6a²b are like terms; Group 2 2m²n and 3mn² are not, because m exponents are 2 vs 1 and n exponents are 1 vs 2.",
    "p5: 4+(−6)=−2, so 4a²b+(−6a²b)=−2a²b; Group 2 is correctly left uncombined with the reason that exponents differ.",
    "p6: The checklist correctly states the coefficient-only addition rule and the do-not-combine rule for non-like terms.",
    "Bilingual comparison: both decks use the same page sequence, formulas, practice items, answer link like-terms-1, and constants special-case statement; English wording changes do not alter the mathematics or teaching sequence.",
    "Deck-level: no figure is used, no exam-provenance claim is made, and the middle-school difficulty and source scope are consistent with the topic 同类项与合并同类项."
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


## Pi 双语修订记录 · JUN-G07-S1-C09-002 · douyin-zh-cn

- 改动　第3页例题的区块“只算系数”原文只重复“系数相加；字母部分不变”，未说明 −2 如何得到。本次只改该区块：指出系数 3 与 −5 相加得 −2，字母部分 x²y 保持不变，并写出关键中间步骤；中英文数字与运算符序列一致，不新增原公式之外的数值。原题、公式、单位、图示数值及练习均保留。
- 演算　独立计算：3x²y−5x²y 的字母部分同为 x²y，所以只需合并系数 3+(−5)=−2，得 −2x²y；练习第1组 4a²b+(−6a²b) 字母部分同为 a²b，4+(−6)=−2，得 −2a²b；第2组 2m²n 与 3mn² 中 m 的指数分别为 2 和 1、n 的指数分别为 1 和 2，对应指数不同，不是同类项，不能合并。
- 另一次模型复核　例题核算：3x²y−5x²y=(3−5)x²y=−2x²y；取x=2、y=3，两边均为−24。练习第1组4a²b与−6a²b字母及指数相同，4+(−6)=−2，故4a²b+(−6a²b)=−2a²b；取a=2、b=3，两边均为−24。第2组2m²n与3mn²中，m、n的指数分别为(2,1)与(1,2)，不是同类项，不能合并；取m=2、n=3分别得24与54，可直接验证。常数项均为同类项，如5+(−7)=−2，边界情形与定义一致。中英文公式、MathML结构、结论一致；练习答案置于练习题之后，未提前原样解答，未偷换条件；本题无单位。阅读稿另有“x²与x不是同类项”及“3块x²加2块x²得5块”的说明，卡片正文虽未逐字保留，但以3x²y与−5x²y及“x指数2、y指数1”的对应指数说明保留了同一关键推理，gallery_alt中的3+2=5也与x²项计数相符，不构成关键解释缺失。英文例题正文句末出现中文句号“。”，仅为非实质性排版问题。
- Skill 构建、DOM 边界、PNG 清单及 ZIP 校验通过。人工视觉检查 NOT_RUN。保留 reviewing。
