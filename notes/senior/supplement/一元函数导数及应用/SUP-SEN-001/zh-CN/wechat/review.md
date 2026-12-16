# Automated bilingual bundle review (human approval NOT_RUN)

Topic: SUP-SEN-001

Edition: wechat-zh-cn

Fingerprint: b1a81bd3beaf5c53229c1c75d4f5c57ab6db9b89d8ef1137b2aa03c28b6d15e0

Bilingual bundle hash: 9d1b0493ed7f309a35f99e49233fd4eb4da4c768a9eabb9d596e4cd327c7e8b2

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
    8,
    9
  ],
  "issues": [],
  "evidence": [
    "Deck-level: topic is an editorial high-school supplement; no claim of exact grade/term, official curriculum coverage, or authentic exam provenance. Goal, series, and cards align with average vs instantaneous rate.",
    "Page 2 (both languages): average rate formula (f(b)-f(a))/(b-a), with a≠b and f(a), f(b) defined; correctly prevents denominator zero and matches the catalog formula.",
    "Page 3 (both languages): derivative figure preset is exact for f(x)=x², P=(1,1), Q=(2,4); secant slope (4-1)/(2-1)=3; tangent at P is y=2x-1 with slope 2; Q→P gives secant→tangent.",
    "Page 4 (both languages): (f(2)-f(1))/(2-1)=(4-1)/1=3, so average rate on [1,2] is 3.",
    "Page 5 (both languages): difference quotient (f(x+h)-f(x))/h defined for h≠0; instantaneous rate stated as finite limit h→0 when it exists, denoted f′(x).",
    "Page 6 (both languages): for f(x)=x² at x=2, (2+h)²-4=4h+h²=h(4+h); with h≠0, quotient is 4+h.",
    "Page 7 (both languages): limit as h→0 of 4+h is 4, so f′(2)=4; no missing sign or one-sided issue.",
    "Page 8 (both languages): practice asks average rate on [2,3] and instantaneous rate at x=3; no answers or answer-revealing figure on the practice page.",
    "Page 9 (both languages): average rate (9-4)/(3-2)=5; instantaneous at x=3: ((3+h)²-9)/h=(6h+h²)/h=6+h for h≠0, limit 6; answer_to matches practice-1.",
    "Bilingual comparison: formulas, variables, endpoints, h≠0 condition, practice IDs, and numeric answers are identical; English uses equivalent high-school wording and the same exact figure. Difficulty is appropriate for an introduction to derivatives."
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
