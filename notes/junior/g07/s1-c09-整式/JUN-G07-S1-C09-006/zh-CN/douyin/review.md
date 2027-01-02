# Automated bilingual bundle review (human approval NOT_RUN)

Topic: JUN-G07-S1-C09-006

Edition: douyin-zh-cn

Fingerprint: 3bc6aa23827e022992a1c061d8c9db26c2e5140dccbb8c5393f32aebd4655d9d

Bilingual bundle hash: 39f7967b4c9578740a5590362e201cc4746e38f54af1827a15f26f00d2822b2e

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
    "Deck-level: both supplied language decks have matching 8-page teaching sequences, formulas, question/answer IDs, stage, mode, and goal; no invented exam provenance is claimed.",
    "Page 1: cover states the structural cue only; both languages agree on 'one sum and one difference' and 'one plus, one minus'.",
    "Pages 2-4: independently verified (a+b)(a-b)=a^2-ab+ab-b^2=a^2-b^2; the middle terms are opposites; no domain restriction is needed for this polynomial identity over the reals.",
    "Page 5: independently verified (x+2)(x-2)=x^2-2x+2x-4=x^2-4; setting a=x and b=2 is correct.",
    "Page 6: practice item (3x+5)(3x-5)=? contains no answer leakage; identifying a=3x and b=5 is valid, giving 9x^2-15x+15x-25.",
    "Page 7: answer is correctly given as (3x+5)(3x-5)=9x^2-25; the flagged error (3x)^2 != 3x^2 is a real common slip, and coefficient squaring is correctly emphasized; answer_to matches sq-practice-1.",
    "Page 8: inverse use a^2-b^2=(a+b)(a-b) is correct; the summary correctly distinguishes expansion left-to-right from factorisation right-to-left.",
    "Translation check: English retains the same formulas, page order, practice/answer pairing, and mathematical tasks; UK spelling 'factorise' is appropriate; wording differences do not change conditions, answers, or pedagogy.",
    "No figure, figure_spec, or figure_scene is used in either deck, so there are no diagram-geometry or figure-answer-leakage claims to verify; this is a static content review, not human or external verification."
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


## Pi 双语修订记录 · JUN-G07-S1-C09-006 · douyin-zh-cn

- 改动　核对第1至8页，未发现公式、代入或答案的数学错误，练习也未提前泄题。问题在于源稿比阅读稿少了有解释力的内容：第1页缺少“为什么没有中间项”的引导和中间项抵消的结论，第2页缺少符合结构的 (x+2)(x−2) 示例，第8页总结过于空泛；阅读稿中另有“记住/Remember”等模板化提示。本次只把这些有价值的数学讲解提炼回中英文源稿：第1页改为以中间项问题引入并点明抵消，第2页补入结构示例，第8页把总结改为先认两项与一加一减再定方向，同时不引入“记住”类口号，未改动公式、图示或练习。
- 演算　独立计算：(a+b)(a−b)=a²−ab+ab−b²=a²−b²，中间两项 −ab 与 +ab 互为相反数；例 (x+2)(x−2)=x²−2x+2x−4=x²−4；练习 (3x+5)(3x−5)=(3x)²−5²=9x²−25，且 (3x)²=9x²，故误写为 3x² 确实是系数未平方。
- 另一次模型复核　逐页复核通过：核心恒等式 (a+b)(a−b)=a²−ab+ab−b²=a²−b² 对任意实数 a、b 成立，并已核对 a=0、b=0、a=b 等边界情形。例题 (x+2)(x−2)=x²−2²=x²−4；取 x=0，两边均为 −4，取 x=±2，两边均为 0。练习 (3x+5)(3x−5)=(3x)²−5²=9x²−25；取 x=0，两边均为 −25，取 x=1，两边均为 −16；把 (3x)² 误写成 3x² 确实是错误，答案页的纠错正确。中英文公式、符号、答案及“expand/factorise”“平方差/差值平方”等术语一致；MathML 标签闭合、结构完整，均正确表示平方与运算符。阅读稿和图集说明中的数学表述（四个乘积 −ab 与 +ab 抵消，留下 a²−b²）正确，也未增添或遗漏关键条件。练习在前页仅设问，下一页才给出代入与纠错；原题的条件没有被更换，卡片仍完整保留“相同两项、一加一减、中间项抵消”的关键推理，仅有合理的补充讲解。
- Skill 构建、DOM 边界、PNG 清单及 ZIP 校验通过。人工视觉检查 NOT_RUN。保留 reviewing。


## Snowball · JUN-G07-S1-C09-006 · f01dca037ecc4e41b0523e44351b864c

Independently derived: (a+b)(a−b)=a²−ab+ab−b²=a²−b². The middle terms −ab and +ab are exact additive inverses for all real/polynomial a,b; no denominator or domain restriction is involved, so there are no lost or extraneous solutions. Boundary tests: a=b gives 0; a=−b gives 0; b=0 gives a²; a=0 gives −b²; a=b=0 gives 0. Numeric check a=2,b=3: (5)(−1)=−5=4−9; a=1,b=−2: (−1)(3)=−3=1−4. Worked example: (x+2)(x−2)=x²−2x+2x−4=x²−4; checks x=0→−4, x=2→0, x=−1→−3=−3, and a=x,b=2 matches the factor order. Practice: (3x+5)(3x−5)=(3x)²−5²=9x²−25; checks x=0→−25, x=1→8(−2)=−16=9−25, x=−1→2(−8)=−16=9−25. The answer card correctly flags (3x)²≠3x² as a common slip because (3x)²=9x², not 3x² (x=1: 9≠3). Expansion and factorisation are correctly stated as inverse directions, and the three catalog formulas are preserved. No units or exact-geometry calculations apply. All six content.json and note.html editions reproduce the same eight-card mathematics and sequence; all three source formulas are present, card 05 cue/takeaway now agree, and the practice/answer linkage is question_id=answer_to="sq-practice-1" with no answer leak on card 06.

Set en.5.cue to 'Square and subtract' and zh-CN.5.cue to '先平方再相减' on all three platforms, then rebuild the editions.

Per the 61 split image-only records: all 48 standalone cards report pale backgrounds, high-contrast dark navy text, legible formulas/superscripts/minus signs, clean margins and no overlaps, collisions, clipping or garbled glyphs at full and phone scales. Page-specific observations: 01 has a two-line cover title, kicker, lead and bottom pattern takeaway; 02 has the shaded identity formula and identify/read-structure blocks; 03 has a²−ab+ab−b² and the 01 multiply-term-by-term block; 04 has the cancellation equation and key-step block; 05 has x²−4, Find/Apply blocks and the correctly labeled bottom takeaway; 06 visibly asks "(3x+5)(3x−5)=?" without leaking the answer; 07 shows 9x²−25 with Correct/Common slip (正确/易错) and coefficient feedback; 08 shows the identity and cleanly wrapped Expand/Factorise (展开/因式分解) summary. Footers and counters are page-specific and consistent across all editions: Douyin "Douyin/抖音 上海初高中数学直通车 @emptyandbetter", WeChat "WeChat/微信 上海初高中数学直通车 ID: emptyandbetter", Xiaohongshu "Xiaohongshu/小红书 初高中数学 ID: 575281238", counters 01 / 08 through 08 / 08. Preview sheets 0 and 6 are orientation aids only; their downscaling/edges are sheet artifacts. Gallery-only fig-01 shows boxes a², crossed −ab and +ab, and −b² with arrows to 0 and lower-left a²−b²; it is legible at phone scale but pixelated at full resolution and is absent from all card HTML. HTML/CSS geometry: fixed 1080×1440 cards with overflow hidden, 64-/56-px vertical padding, 104-px two-line cover heading and centered cover content; manifests report no errors, only the intentional cover large-gap warning (413px en, 453px zh), and cover headline 18.7px/19.3px at 180 scale. This geometry places the core cover title within the y=180..1260 center-square simulation; footers and bottom takeaways may extend into the allowed crop zone.

Human visual review NOT_RUN. Publication unchanged.
