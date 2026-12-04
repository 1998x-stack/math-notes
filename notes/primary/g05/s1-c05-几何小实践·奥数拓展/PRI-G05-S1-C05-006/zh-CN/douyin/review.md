# Automated bilingual bundle review (human approval NOT_RUN)

Topic: PRI-G05-S1-C05-006

Edition: douyin-zh-cn

Fingerprint: 14f463aef215300eca31242cdaf8fb1fcc51524e4b1543e65c2eeff58d1412eb

Bilingual bundle hash: 1bf0a4672178ae7f7633418594e5525a12d441a85716d69b1baadbb261851e32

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
    "Page 1 cover states the equal-area side-wing goal and key result; it does not claim exam provenance or unverified source status.",
    "Page 2: A(0,0), B(6,0), C(4,4), D(1,4) gives AB=6, CD=3, height=4, AB∥CD; O=AC∩BD=(8/3,8/3). Area(ABD)=Area(ABC)=12, Area(ABO)=8, so S_AOD=S_BOC=4; figure geometry and formula agree.",
    "Page 3: Trapezoid area = (6+3)×4÷2 = 18 cm²; with bottom 8 and top 2, wings total 8, so each wing = (18−8−2)÷2 = 4 cm²; total 8+2+4+4=18, consistent.",
    "Page 4: Similarity AOB~COD follows from AB∥CD; AB:CD=6:3=2:1, so area ratio=4:1; 8:2=4:1 verifies S_AOB:S_COD=AB²:CD².",
    "Page 5: AB=8, CD=4, height=6 gives total area=(8+4)×6÷2=36 cm²; given AOB=16 and COD=4, wings sum=16, so S_AOD=8 cm²; this is also consistent with similar-triangle heights 4 and 2.",
    "Page 6: (36−16−4)÷2=8 cm²; the answer follows from the equal-wing result and matches the practice prompt.",
    "Bilingual check: zh-CN and en have the same six-page order, givens, formulas, figure_scene, and answers; translations preserve 同底等高/share base and equal heights, 公共/common, 侧翼/side wing, and 面积比/area ratio. No math-changing discrepancy found."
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
