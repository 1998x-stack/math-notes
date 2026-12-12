# Automated bilingual bundle review (human approval NOT_RUN)

Topic: EXT-GEO-ellipse-chord-midpoint

Edition: douyin-zh-cn

Fingerprint: afeb7d1239025ddbc52756a5bebc6db6996566cfe33bf05a75e292cb8110ec17

Bilingual bundle hash: 5f43d66ad81143ba1cc72cbbed0ff725ce508aa79807b40acff30ac9d028608b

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
    "Page 2 relation verified: substituting A=M+v, B=M−v with v=(dx,dy)/2 into x²/a²+y²/b²=1 and subtracting gives x0·dx/a² + y0·dy/b² = 0.",
    "Page 4 example verified: M=(2,3/2) lies inside x²/16+y²/9=1; k=−(9·2)/(16·3/2)=−3/4. The stated endpoints (0,3) and (4,0) lie on the ellipse, have midpoint (2,3/2), and give slope −3/4.",
    "Pages 5–6 practice verified: M=(3,2) satisfies 9/25+4/16=61/100<1, so it is interior; M≠O and y0=2≠0; k=−(16·3)/(25·2)=−24/25. The answer card gives the same slope and flags the exceptions.",
    "Page 3 exceptions verified: M=O makes the relation 0=0, so central chord direction is unrestricted; M≠O with y0=0 forces dx=0, so the chord is vertical and has no finite slope.",
    "Both zh-CN and en decks contain the same formulas, conditions, example, practice, answer, question_id/answer_to pairing, and exception cases; no figures are used, so there are no diagram-geometry checks to perform."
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
