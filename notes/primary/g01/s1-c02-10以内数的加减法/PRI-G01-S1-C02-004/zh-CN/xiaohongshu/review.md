# Editorial revision: PRI-G01-S1-C02-004

Original card 04 correctly shows five crossed-out counters, leaving zero. Clarify that a number minus itself is a separate operation from subtracting zero; avoid suggesting the learner must check for zero first. All three practice calculations independently verified.

Edition: zh-CN/xiaohongshu

- Content SHA-256: a30d70c15a35510cd17254fab0388e9967121a3383aa8478812ecf792571c3c7
- HTML SHA-256: 0988afbc98fbca4e4f47565e0be4d362dd9de2f45cc5a490ee130e0eaf542ac2
- PNG manifest SHA-256: a49dc25c7633bfa8d2cdfa4d55fac5796a4ad516acbc886d2fde6551576a9de5
- Prior review SHA-256: cf88a665e2df5816b2200cfe2aa029a2d6efd305888e2b5c2c86e913cc4a0677 (historical only; available in Git)
- Schema, bilingual structure, communication and deterministic browser export: PASS.
- Independent math agent on revised assets: NOT_RUN. Editorial findings above are not human approval.
- Human visual and cross-edition visual review: NOT_RUN.
- Publication remains reviewing; math and visual pending.


## Pi 双语修订记录 · PRI-G01-S1-C02-004 · xhs-zh-cn

- 改动　第1页源稿中文“5个圆片，添0个？”和英文“5 counters; add 0?”都是不完整问句，不能独立成卡；阅读稿中文还写成“还剩几个”，把添0的加法问成剩余，运算含义错误。第5页练习提示“看0或看相等”/“See 0 or equal”直接暴露按0或相等数判断答案的捷径，与先分辨运算的目标冲突并提前泄题。现改为完整、明确求总数的封面问题，并把练习提示改为中性的先想再算。其余例题与答案核验无误。
- 演算　独立核验：5+0=5，0+5=5，5−0=5，5−5=0；练习7+0=7，7−0=7，7−7=0，三题答案唯一且条件充分。封面问题改为求总数，避免把添0误写成剩余；练习提示不再直接提示看0或看相等。
- 另一次模型复核　已逐页复核中英文卡片、公式、练习、答案及阅读稿中的补充讲解。例证核算：5+0=5；由加法交换得0+5=5；5−0=5；5个全部拿走时5−5=0。练习题7+0=7、7−0=7、7−7=0，均未在前页以7原样给出答案，但可由已讲规则推出，且答案页给出规则理由。代入一般非负整数也成立：a+0=a，a−0=a，a−a=0；练习与示例均满足被减数不小于减数，无适用条件问题。中英文结论、运算符号、顺序和数字一致；MathML中的5+0=5、5−0=5、5−5=0及练习答案7+0=7、7−0=7、7−7=0的运算符与操作数均对应正确。原题条件未被偷换，封面问句只是补全了“一共有几个”的表达。阅读稿中的“添0即不添、拿走0即不拿走、5个全部拿走则一个也没有、区分加0/减0/减去本身”等关键讲解均已由卡片正文或理由覆盖，无关键推理遗失。gallery_alt中的“5个圆片加0个仍为5个”仅作数学说明核对，与5+0=5一致。无单位或几何参数需核算，亦不据此确认任何像素或图形呈现。
- Skill 构建、DOM 边界、PNG 清单及 ZIP 校验通过。人工视觉检查 NOT_RUN。保留 reviewing。


## Pi 双语修订记录 · PRI-G01-S1-C02-004 · xhs-zh-cn

- 改动　第4页示例的第一个区块原先只是重抄公式“5−5=0”，没有说明为何得0；改为比较拿走的5个与原有的5个同样多，讲清关键理由，同时保留公式与第二个区块的图示。
- 演算　独立核验：5+0=5，0+5=5；5−0=5；5−5=0，因为拿走的5个与原有的5个同样多，一个也不剩。练习 7+0=7，7−0=7，7−7=0，与答案页一致。
- 另一次模型复核　逐页核算：5+0=5、0+5=5、5−0=5、5−5=0均成立；练习7+0=7、7−0=7、7−7=0，答案页三式及“加0或减0后数不变、一个数减去它本身得0”的理由正确，且练习未在前页原样给出答案。中英文卡片的条件、算式与结论一致；MathML中的mn、mo、mrow、mtable、mtr、mtd层级及三行答案完整，运算符为+、−、=，无单位或数值参数冲突。原稿“算”和“Work”改为“想”和“Think”后，补充了“拿走5个与原有5个同样多”的关键推理，未偷换原题条件，学生可从卡片读到该推理。gallery_alt中“5个圆片，添0个，仍是5个”与“5 counters + no counters = 5 counters”在数学上都对应5+0=5，未发现阅读稿独有的条件遗失。
- Skill 构建、DOM 边界、PNG 清单及 ZIP 校验通过。人工视觉检查 NOT_RUN。保留 reviewing。


## Snowball asset binding · cd19372abe824c168870186ad4f1c4e4

The preceding asset hashes identify historical revision `143a155f6324ec10ce01018dc522a5a952102bc2`. The following digests identify this edition for the current review. Publication and human approval are unchanged.

- Content SHA-256: 40ff28261dbf7781781a571a04fcbf29ee528588deff1af78e718fa5bcdf6155
- HTML SHA-256: fb3b07d0abda9e7f336a6c0809ddf1c918f87fca5fd51b590adb9d5dcb568efe
- PNG manifest SHA-256: 3afe12489bc76bd64d84ba5b15fdf379bd092275cd5b44031eb1a124aa34efe6

## Snowball · PRI-G01-S1-C02-004 · cd19372abe824c168870186ad4f1c4e4

For a collection S, joining an empty collection to either end gives the same count. Removing the empty set leaves S. Removing S from itself leaves nothing. Thus 5 + 0 and 5 − 0 both give 5, whereas 5 − 5 gives 0. Independent checks on counts 0 through 10 include the empty case where all three answers coincide. The three practice results in order are 7, 7 and 0.

The original problems are unchanged. Both languages distinguish taking nothing away from removing the whole collection. The three practice expressions now use separate MathML rows with question marks. The next page answers the same rows in order.

Reviewed the six-card sequence at thumbnail and phone size, distinct native-scale content with blank rows collapsed and the six account identities. All 36 card bodies matched across platforms within language. The cover now keeps subtract and 0 together and shows five counters. Cards 2 and 3 keep five full counters. Card 4 crosses out all five. Card 5 keeps the three rows distinct. The Chinese explanation on card 6 now ends on the same line as its result. The separate gallery shows five counters on both sides of the arrow.

Human approval remains pending.


## Snowball asset binding · 4f75d4e76b394c428d260c2cdcdb38d7

The preceding asset hashes identify historical revision `8f7128cd60ec411397bdb3e6257a35f7515484e2`. The following digests identify this edition for the current review. Publication and human approval are unchanged.

- Content SHA-256: 40ff28261dbf7781781a571a04fcbf29ee528588deff1af78e718fa5bcdf6155
- HTML SHA-256: 6938922f5496ec7c79c8f20945231f15710514dd70c424684910b12e80f658d2
- PNG manifest SHA-256: 03ee57de52fa0c1a97236fa8b94ac445ec41f1c6ae575b817d3899d318d7684c


## Snowball asset binding · 870df724db53482a8d9867a1e9fe321a

The preceding asset hashes identify historical revision `af220233784996e223569aa5fdac934c88fec9cc`. The following digests identify this edition for the current review. Publication and human approval are unchanged.

- Content SHA-256: 40ff28261dbf7781781a571a04fcbf29ee528588deff1af78e718fa5bcdf6155
- HTML SHA-256: 6eb57f59c04dfbdc77ea3882932e710edb6d49e6cec73b3fc6957a261cb28cad
- PNG manifest SHA-256: 03ee57de52fa0c1a97236fa8b94ac445ec41f1c6ae575b817d3899d318d7684c


## Snowball asset binding · 3aa2058e7ff44dc6baf07d3eee73615b

The preceding asset hashes identify historical revision `095c7624607f81d9689031d122470402bf1b8331`. The following digests identify this edition for the current review. Publication and human approval are unchanged.

- Content SHA-256: b258620447fddadbeaea60448d058574cd47710f36ce52e7182b220ba2cc469d
- HTML SHA-256: 57764ac70313031ad501db5ffdc9aeb87f51a73f218e0baebae8aa31a2286731
- PNG manifest SHA-256: 414e6fefb722932b5e2eaa53a0818efb541f3dfa2454f34e0e327096f2c11179


## Snowball · PRI-G01-S1-C02-004 · 3aa2058e7ff44dc6baf07d3eee73615b

Independent count-set check: for a nonnegative whole-number collection S of size 5, adding 0 is S∪∅ with |S∪∅|=5, subtracting 0 is S∖∅ with |S∖∅|=5, and removing the same collection is S∖S=∅ with |S∖S|=0. Thus a+0=a, a−0=a and a−a=0 for every a in the lesson domain 0..10; the degenerate case a=0 gives 0 for all three but is not used as a misleading example. Card-by-card values: cover 5 counters plus 0 remains 5; card 2 gives 5+0=5 and 0+5=5; card 3 gives 5−0=5; card 4 gives 5−5=0 via removing the same 5 present; card 5 asks 7+0=?, 7−0=?, 7−7=? with all operands present and unique results 7, 7, 0; card 6 answers in the same order as 7+0=7, 7−0=7, 7−7=0. There are no lost or extraneous solutions because each expression determines a unique value; all subtractions have subtrahend 0 or equal to the minuend, so no underflow/negative-result issue arises within primary counting. Counter graphics agree: five filled counters on cover and cards 2–3, five crossed counters on card 4, three separate rows on cards 5–6. No units, continuous domains, geometry, or equality conditions require further checking. Independent grep found no img/fig-01 reference in note.html and no figure field in content.json; all six illustrations.json entries point only to optional gallery asset fig-01.png (shared SHA-256 01f8c735...).

Replace only en.1.cue 'See 0' with 'Key rule' and zh-CN.1.cue '先看0' with '关键规则' across all six editions; keep title, lead, formulas, five-counter display, takeaway text, block text, layout, card count, practice/answer linkage q1, platform footers and all other cards unchanged.
Replace only en.2.cue 'See result' with 'Remember' and zh-CN.2.cue '看结果' with '记住' across all six editions; keep title, lead, formula 5+0=5, example 0+5=5, block text, takeaway text, layout, card count, practice/answer linkage q1, platform footers and all other cards unchanged.
Replace only en.3.cue 'Check result' with 'Remember' and zh-CN.3.cue '再看结果' with '记住' across all six editions; keep title, lead, formula 5−0=5, example 5−0=5, block text, takeaway text, layout, card count, practice/answer linkage q1, platform footers and all other cards unchanged.
Replace only en.4.cue 'See condition' with 'Remember' and zh-CN.4.cue '看条件' with '记住' across all six editions; keep title, lead, formula 5−5=0, block headings and text ('拿走5个，和盘里原有的5个同样多。'/'Take away 5, the same number as the 5 counters there.' and crossed-out counters), takeaway text, layout, card count, practice/answer linkage q1, platform footers and all other cards unchanged.
Replace only en.6.cue 'Check reason' with 'Remember' and zh-CN.6.cue '对照理由' with '记住' across all six editions; keep title, lead, answer rows 7+0=7, 7−0=7, 7−7=0, block heading and reason text, takeaway text, layout, answer_to q1 linkage, platform footers and all other cards unchanged.
Preserve the historical review and append verified current hashes with the prior commit.

Reconciled the 43 supplied split-pass records. Full card observations: EN Douyin, EN WeChat and EN Xiaohongshu cards 01–06 all show crisp cream cards with dark-green/green/rust high-contrast text, headers left/right, exact platform footer and page counter, titles fully inside margins, no clipping, overlap or collision; cards 02–03 show five filled dots matching 5+0=5 and 5−0=5; card 04 shows five circled-X counters matching 5−5=0; card 05 shows three legible rows 7+0=?, 7−0=?, 7−7=? with a large blank lower area; card 06 shows the three answers and complete Why/Remember text; the English preview sheets en-douyin-0.jpg, en-wechat-0.jpg and en-xiaohongshu-0.jpg show all six titles, footers and counters for orientation only. ZH Douyin, ZH WeChat and ZH Xiaohongshu cards 01–06 likewise show crisp dark-green-on-cream high-contrast text, exact footers and counters, five filled circles on cards 01–03, five crossed circles on card 04, three legible question rows on card 05 and three answer rows on card 06 with complete 理由/记住 sections; no clipping, collision or garbled Chinese glyphs; card 01 has a large blank region, consistent with the manifested large-gap advisory rather than clipping; preview sheets zh-CN-douyin-0.jpg, zh-CN-wechat-0.jpg and zh-CN-xiaohongshu-0.jpg show the six-card layout only. The gallery figure fig-01.png shows five filled dots plus one hollow circle, a plus sign, an arrow and five filled dots on the right; its labels are absent and it is not used by any card. All 36 full cards are unclipped in the supplied image records; the preview sheets were treated only as review aids.

Human visual review NOT_RUN. Publication unchanged.
