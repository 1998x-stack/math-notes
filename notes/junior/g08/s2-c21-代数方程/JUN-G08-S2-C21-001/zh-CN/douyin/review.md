# Automated bilingual bundle review (human approval NOT_RUN)

Topic: JUN-G08-S2-C21-001

Edition: douyin-zh-cn

Fingerprint: c7ca5f414ac1cea52c09bf70b7b81f85ba5e4b0ab5a89b2e7b4eac57d459b07f

Bilingual bundle hash: 4fb5347d3c838f73c51e427d5e3e3bb8519b6048b48e9261186494c6a4e1238f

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
    "Deck-level: topic JUN-G08-S2-C21-001 is Grade 8 term 2 chapter 21 '整式方程'; both decks stay within one-variable polynomial equations and factorization/degree reduction; no exam provenance or outside source claim is made.",
    "Page 2: zero-product property AB=0 => A=0 or B=0 is valid for real polynomial factors; the stated condition to make one side zero is necessary for applying it; no false converse or domain restriction is asserted.",
    "Page 3: independently expanded x(x-2)(x+2) = x^3 - 4x; substituting x=-2,0,2 gives 0, so the three roots are complete for the cubic example.",
    "Page 4: practice says x^3 - x = 0 and asks for all real roots; it does not print the factorization or roots; the hint only suggests taking the common factor x, leaving the full factorization and root set for the student.",
    "Page 5: independently expanded x(x-1)(x+1) = x^3 - x; substituting x=-1,0,1 gives 0; the answer card immediately follows q1 via answer_to q1 and gives the roots plus the zero-product reason.",
    "Pages 1-6 translation: Chinese and English use identical MathML formulas, root sets, question_id/answer_to pairing, and instructional sequence; wording differences such as shorter English titles are compensated by the same lead/takeaway tasks and do not change the mathematics.",
    "Pages 1-6 pedagogy: student-feed sequence cover -> concept -> worked example -> practice -> answer -> recap is complete; difficulty (common factor plus difference of squares) matches Grade 8 and the source scope; no figures or geometry-dependent claims are present."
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

## Pi 双语修订记录 · JUN-G08-S2-C21-001 · douyin-zh-cn

- 改动　补回历史异议的适用条件并吸收阅读稿：封面 lead 改“整式方程两边都是整式；可因式分解时用零积性质求根。/ Both sides polynomials; factor when possible.”、takeaway 改“一边为0且可分解时，先分解再逐因式求根。/ With one side 0 and factorable, solve each factor.”，补“图 1｜x(x−2)(x+2)=0：分别令三个因式为零 / Fig. 1 | x(x−2)(x+2)=0: zero each factor.”块并归档阅读稿附图（sha256 a99d1ee6…），消除 text_only_cover；第2页 lead 改“整式方程两边都是整式；可因式分解时用零积性质：若 AB=0，则 A=0 或 B=0。/ Polynomials on both sides; when factorable, AB=0 ⇒ A=0 or B=0.”、takeaway 改“乘积为0则至少一个因式为0；不能直接除以含未知数的因式。/ Product 0 means a factor is 0; do not divide by a variable factor.”，补明“两边都是整式”定义与防失根提醒；第6页 lead 改“解可因式分解的整式方程时按顺序检查。/ For factorable polynomial equations, check in order.”、takeaway 改“解可因式分解的整式方程：先化0，再分解、逐因式求根并回代。/ Factorable polynomial equations: make 0, factor, solve each factor, substitute back.”，不再泛化到不可因式分解的整式方程。六版重新导出，无阅读稿漂移，布局/通信/一致性通过。
- 演算　整式方程两边均为整式；零积性质：实数范围内 AB=0 ⇔ A=0 或 B=0（至少一个因式为0），故不能直接除以含未知数的因式（会漏解）。例题 x³−4x=x(x²−4)=x(x−2)(x+2)=0，令 x=0、x−2=0、x+2=0 得根 0、2、−2；代回：0=0，8−8=0，−8+8=0。练习 x³−x=x(x²−1)=x(x−1)(x+1)=0，令各因式为0 得 x=0、1、−1；代回均得 0，练习页未提前给出根。限定的必要性：x²+1=0 是一边为0的整式方程，但实数范围内不能分解为一次因式且无实根，故方法只适用于“可因式分解的整式方程”。
- 独立复核　中英文六版结构、数值、公式与 MathML 一致；build(content.json)==note.html，无 reading-edition 残留；tools/verify_repair_topic.py JUN-G08-S2-C21-001 输出 `"ok": true`；communication、parity、DOM 布局、audit（无 text_only_cover）、PNG 清单与 ZIP 校验通过；illustrations.json 哈希与 figures/fig-01.png 一致。
- NOT_RUN visual　人工视觉审查未执行，现有 PNG 来自 Skill export.py，视觉验收保持 NOT_RUN。
- 保留 reviewing　publication.json 未改动，生产状态保持 reviewing。
