# Automated bilingual bundle review (human approval NOT_RUN)

Topic: SEN-G11-S2-C12-008

Edition: douyin-zh-cn

Fingerprint: e367b0173b1491bb2f24f7bcef786684f656b0a9dec6f377f8f8fd7ebc65c1e6

Bilingual bundle hash: e5a1902f8f099a71f8c34b8826a108e779c3ba28a2ed10b40a28827a693928fa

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
    "Page 2 (both languages): For y²=2px with p>0, focus is (p/2,0) and directrix x=−p/2. |PF|=sqrt((x−p/2)²+y²)=sqrt(x²+px+p²/4)=x+p/2 because x≥0; e=1 is correct.",
    "Page 3: At x=p/2 on y²=2px, y²=p² so y=±p; endpoint separation is 2p, matching the latus rectum formula |AB|=2p.",
    "Page 4: With A,B distinct on the parabola and focus F on segment AB, |AB|=|AF|+|BF|. Substituting |AF|=x₁+p/2 and |BF|=x₂+p/2 gives x₁+x₂+p; the segment condition avoids the one-intersection axis case.",
    "Page 5: y²=12x gives p=6 and F(3,0). A(9,6√3): 108=12·9; B(1,−2√3): 12=12·1. Slopes AF and FB are both √3, and x-order 9>3>1 places F between A and B. Formula gives 9+1+6=16; direct distance sqrt(8²+(8√3)²)=16.",
    "Pages 6–7: y²=8x gives p=4 and F(2,0). A(4,4√2): 32=8·4; B(1,−2√2): 8=8·1. Slopes AF and FB are both 2√2, and x-order 4>2>1 places F between A and B. Formula applies and gives 4+1+4=9; direct distance sqrt(3²+(6√2)²)=9.",
    "Both zh-CN and en decks use the same 7-page sequence, identical MathML formulas and identical numerical answers; the English block/takeaway explicitly retains 'F lies on segment AB', preserving the key focal-chord condition.",
    "No figures are present, so there is no diagram geometry to verify. Source metadata uses the requested immutable GitHub blob URL and makes no fabricated exam-provenance claim."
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
