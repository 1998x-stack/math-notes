# Editorial revision: PRI-G01-S1-C02-004

Original card 04 correctly shows five crossed-out counters, leaving zero. Clarify that a number minus itself is a separate operation from subtracting zero; avoid suggesting the learner must check for zero first. All three practice calculations independently verified.

Edition: en/douyin

- Content SHA-256: f9e5314f1b60f20895033773f14b8c470dc51fb9daef98b54747e08a77226cfa
- HTML SHA-256: f5126925c50ae0f7ef513d2bfe320741c90ac173e971305784ef945aae8445d0
- PNG manifest SHA-256: 1d4122b3f55d998b768bdcdfba2d27b50c6f788e11605bf32dcfb49185e44ff2
- Prior review SHA-256: 928428301e190cfa19fea548bcd7e8246979022614079e06d6dd8a70b659dcbe (historical only; available in Git)
- Schema, bilingual structure, communication and deterministic browser export: PASS.
- Independent math agent on revised assets: NOT_RUN. Editorial findings above are not human approval.
- Human visual and cross-edition visual review: NOT_RUN.
- Publication remains reviewing; math and visual pending.


## Pi 双语修订记录 · PRI-G01-S1-C02-004 · douyin-en

- 改动　第1页源稿中文“5个圆片，添0个？”和英文“5 counters; add 0?”都是不完整问句，不能独立成卡；阅读稿中文还写成“还剩几个”，把添0的加法问成剩余，运算含义错误。第5页练习提示“看0或看相等”/“See 0 or equal”直接暴露按0或相等数判断答案的捷径，与先分辨运算的目标冲突并提前泄题。现改为完整、明确求总数的封面问题，并把练习提示改为中性的先想再算。其余例题与答案核验无误。
- 演算　独立核验：5+0=5，0+5=5，5−0=5，5−5=0；练习7+0=7，7−0=7，7−7=0，三题答案唯一且条件充分。封面问题改为求总数，避免把添0误写成剩余；练习提示不再直接提示看0或看相等。
- 另一次模型复核　已逐页复核中英文卡片、公式、练习、答案及阅读稿中的补充讲解。例证核算：5+0=5；由加法交换得0+5=5；5−0=5；5个全部拿走时5−5=0。练习题7+0=7、7−0=7、7−7=0，均未在前页以7原样给出答案，但可由已讲规则推出，且答案页给出规则理由。代入一般非负整数也成立：a+0=a，a−0=a，a−a=0；练习与示例均满足被减数不小于减数，无适用条件问题。中英文结论、运算符号、顺序和数字一致；MathML中的5+0=5、5−0=5、5−5=0及练习答案7+0=7、7−0=7、7−7=0的运算符与操作数均对应正确。原题条件未被偷换，封面问句只是补全了“一共有几个”的表达。阅读稿中的“添0即不添、拿走0即不拿走、5个全部拿走则一个也没有、区分加0/减0/减去本身”等关键讲解均已由卡片正文或理由覆盖，无关键推理遗失。gallery_alt中的“5个圆片加0个仍为5个”仅作数学说明核对，与5+0=5一致。无单位或几何参数需核算，亦不据此确认任何像素或图形呈现。
- Skill 构建、DOM 边界、PNG 清单及 ZIP 校验通过。人工视觉检查 NOT_RUN。保留 reviewing。


## Pi 双语修订记录 · PRI-G01-S1-C02-004 · douyin-en

- 改动　第4页示例的第一个区块原先只是重抄公式“5−5=0”，没有说明为何得0；改为比较拿走的5个与原有的5个同样多，讲清关键理由，同时保留公式与第二个区块的图示。
- 演算　独立核验：5+0=5，0+5=5；5−0=5；5−5=0，因为拿走的5个与原有的5个同样多，一个也不剩。练习 7+0=7，7−0=7，7−7=0，与答案页一致。
- 另一次模型复核　逐页核算：5+0=5、0+5=5、5−0=5、5−5=0均成立；练习7+0=7、7−0=7、7−7=0，答案页三式及“加0或减0后数不变、一个数减去它本身得0”的理由正确，且练习未在前页原样给出答案。中英文卡片的条件、算式与结论一致；MathML中的mn、mo、mrow、mtable、mtr、mtd层级及三行答案完整，运算符为+、−、=，无单位或数值参数冲突。原稿“算”和“Work”改为“想”和“Think”后，补充了“拿走5个与原有5个同样多”的关键推理，未偷换原题条件，学生可从卡片读到该推理。gallery_alt中“5个圆片，添0个，仍是5个”与“5 counters + no counters = 5 counters”在数学上都对应5+0=5，未发现阅读稿独有的条件遗失。
- Skill 构建、DOM 边界、PNG 清单及 ZIP 校验通过。人工视觉检查 NOT_RUN。保留 reviewing。


## Snowball asset binding · cd19372abe824c168870186ad4f1c4e4

The preceding asset hashes identify historical revision `143a155f6324ec10ce01018dc522a5a952102bc2`. The following digests identify this edition for the current review. Publication and human approval are unchanged.

- Content SHA-256: 58b79a45899826a068076bee68a16f7cb036d6e740b9af1477c208309bf72a98
- HTML SHA-256: 1f35839c455eb76daa0c7878dc60186d91f50dae07fd143590c571b7c6aa343e
- PNG manifest SHA-256: 784ec75e2490c13c8e12993f37693efd47cf85cec0683440c2730f5f95856375

## Snowball · PRI-G01-S1-C02-004 · cd19372abe824c168870186ad4f1c4e4

For a collection S, joining an empty collection to either end gives the same count. Removing the empty set leaves S. Removing S from itself leaves nothing. Thus 5 + 0 and 5 − 0 both give 5, whereas 5 − 5 gives 0. Independent checks on counts 0 through 10 include the empty case where all three answers coincide. The three practice results in order are 7, 7 and 0.

The original problems are unchanged. Both languages distinguish taking nothing away from removing the whole collection. The three practice expressions now use separate MathML rows with question marks. The next page answers the same rows in order.

Reviewed the six-card sequence at thumbnail and phone size, distinct native-scale content with blank rows collapsed and the six account identities. All 36 card bodies matched across platforms within language. The cover now keeps subtract and 0 together and shows five counters. Cards 2 and 3 keep five full counters. Card 4 crosses out all five. Card 5 keeps the three rows distinct. The Chinese explanation on card 6 now ends on the same line as its result. The separate gallery shows five counters on both sides of the arrow.

Human approval remains pending.


## Snowball asset binding · 4f75d4e76b394c428d260c2cdcdb38d7

The preceding asset hashes identify historical revision `8f7128cd60ec411397bdb3e6257a35f7515484e2`. The following digests identify this edition for the current review. Publication and human approval are unchanged.

- Content SHA-256: 58b79a45899826a068076bee68a16f7cb036d6e740b9af1477c208309bf72a98
- HTML SHA-256: 62dbed2198487d6d9b71d8af8518ee3049e371c9fc7c79c1c9b18e6e028f67a3
- PNG manifest SHA-256: db30b79d2e43da027230743b05ab04f4d0bc92d89bac8155a3beaa73ab26fc00


## Snowball asset binding · 870df724db53482a8d9867a1e9fe321a

The preceding asset hashes identify historical revision `af220233784996e223569aa5fdac934c88fec9cc`. The following digests identify this edition for the current review. Publication and human approval are unchanged.

- Content SHA-256: 58b79a45899826a068076bee68a16f7cb036d6e740b9af1477c208309bf72a98
- HTML SHA-256: fb61d01e5e131e9fe620e84ffb11a16908cfd34d0ba921e85bb26318f000cb5e
- PNG manifest SHA-256: db30b79d2e43da027230743b05ab04f4d0bc92d89bac8155a3beaa73ab26fc00
