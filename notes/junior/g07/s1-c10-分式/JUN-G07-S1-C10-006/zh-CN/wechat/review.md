# Automated bilingual bundle review (human approval NOT_RUN)

Topic: JUN-G07-S1-C10-006

Edition: wechat-zh-cn

Fingerprint: 1719a613910b82cdfa47e96aae8fddd0ab81200b87f59f79641a0fef86400c7a

Bilingual bundle hash: 29a8b66e7fbf7513acd4a326c8996fdd39733bda14b2d06d4f3e352e867eafba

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
    "Deck-level: zh-CN and en each contain 7 cards in the same order, with the same formulas, denominator restrictions, practice ID sub-practice-1, and answer linkage answer_to sub-practice-1; the three platform variants per language preserve the same mathematical content.",
    "Page 2: Verified A/C ± B/C = (A±B)/C with C≠0; numeric check A=1, B=2, C=3 gives 1/3+2/3=1=(1+2)/3.",
    "Page 3: Verified A/B ± C/D = (AD±BC)/(BD) with B,D≠0; numeric check A=1, B=2, C=3, D=4 gives 1/2+3/4=5/4 and (1·4+2·3)/(2·4)=10/8=5/4.",
    "Page 4: 1/(x−1)+1/(x+1)=((x+1)+(x−1))/(x²−1)=2x/(x²−1), with x≠±1; check x=2 gives 1+1/3=4/3=4/3.",
    "Page 5: 2x and x²−1 have no nonconstant common polynomial factor because x²−1=(x−1)(x+1) and 2x=2·x; under x≠±1, 2x/(x²−1) is already simplified.",
    "Pages 6–7: 2/(x+2)−1/(x−2)=[2(x−2)−(x+2)]/(x²−4)=(x−6)/(x²−4), x≠±2; check x=0 gives 2/2−1/(−2)=3/2 and (−6)/(−4)=3/2; check x=3 gives 2/5−1=−3/5 and (−3)/(5)=−3/5.",
    "Translation check: English pages preserve the Chinese definitions, C≠0 and B,D≠0 assumptions, x≠±1 and x≠±2 restrictions, practice/answer pairing, and the same simplification claim; no mathematical claim changes across languages.",
    "Source scope: topic is Grade 7 first-semester rational-expression addition/subtraction; the note uses only the common-denominator prerequisite and does not assert unverified exam provenance or broader curriculum coverage.",
    "No figures are used, so diagram-coordinate and figure-label checks do not apply; all checked content is algebraic."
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


## Pi 双语修订记录 · JUN-G07-S1-C10-006 · wechat-zh-cn

- 改动　第2页的“关键”只重复了分母不变的结论，补入同分母加减的示例，并说明为什么只合并分子。第3页“步骤”过于笼统，补入通分示例，并说明不同分母对应不同份的大小。第4页“通分”跳过第一项同乘 x+1、第二项同乘 x−1 的关键过程，现补全。第5页未分解 x²−1 就断定没有公因式，现补上 (x−1)(x+1) 的依据。第6页正文含“不要看下一页”这类平台用语，改为数学提示，并说明第二项分子须整体相减。第1、7页原稿的数学与限制正确，未改。英文与中文同步，并保留相同的数字和运算符顺序。
- 演算　独立核验：1/(x−1)+1/(x+1)=[(x+1)+(x−1)]/(x²−1)=2x/(x²−1)，且 x≠±1；x²−1=(x−1)(x+1) 与 2x 无公因式。练习：2/(x+2)−1/(x−2)=[2(x−2)−(x+2)]/(x²−4)=(2x−4−x−2)/(x²−4)=(x−6)/(x²−4)，原式要求 x≠2 且 x≠−2，分子 x−6 与 x²−4=(x−2)(x+2) 无公因式。算术例：2/5+1/5=3/5；1/2+1/3=3/6+2/6=5/6。
- 另一次模型复核　逐页核算无误。同分母公式在 C≠0 时成立；异分母公式在 B、D≠0 时成立，通分得 (AD±BC)/(BD)。例 1/(x−1)+1/(x+1) 中，取 x=0 得 −1+1=0，右侧 0/(−1)=0；取 x=2 得 1+1/3=4/3，右侧 4/3=4/3，且 x=±1 时原分母为 0，须排除。2x 与 x²−1=(x−1)(x+1) 无公因式，确为最简。练习 2/(x+2)−1/(x−2) 的通分分子为 2(x−2)−(x+2)=x−6；取 x=0 得 1+1/2=3/2，答案 (−6)/(−4)=3/2；取 x=3 得 2/5−1=−3/5，答案 (−3)/(5)=−3/5；x=±2 为原式禁值。中英文公式、条件、括号及减号分配一致；MathML 分子、分母、上标和括号结构正确；讲解中“补乘同时作用于分子分母”“保留原限制”“第二项分子整体相减”等关键推理均保留在卡片正文。练习页未提前给出答案，仅在后续 answer_to 页解答；gallery_alt 的数学说明与例题一致，仅核对了其数学内容。
- Skill 构建、DOM 边界、PNG 清单及 ZIP 校验通过。人工视觉检查 NOT_RUN。保留 reviewing。
