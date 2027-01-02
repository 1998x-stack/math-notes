# Editorial revision: PRI-G01-S1-C01-004

Original zh-CN and en/xiaohongshu card 02 PNGs showed three apples and two pears correctly. Clarify one unmatched apple (not removed) and replace ambiguous English 'check left' with explicit unmatched-object language.

Edition: zh-CN/xiaohongshu

- Content SHA-256: 48e15bd3723f6b824f359e28e3dc18338c408ad7b575ce517a2b70c8dc1fabc9
- HTML SHA-256: 0a841a17a91631600e4b73003346ca3f9dcf6b35da3154f97768cada32f8543e
- PNG manifest SHA-256: 9b108f4d3ad91f832abe32ab3979387ab9186b64db3852f877bb624d9b9b5086
- Prior review SHA-256: 4c1c8c3a8aa77ad0d6260fe9e9a0d09ecb493129985e84f97599d53e51f395eb (historical only; available in Git)
- Schema, bilingual structure, communication and deterministic browser export: PASS.
- Independent math agent on revised assets: NOT_RUN. Editorial findings above are not human approval.
- Human visual and cross-edition visual review: NOT_RUN.
- Publication remains reviewing; math and visual pending.


## Pi 双语修订记录 · PRI-G01-S1-C01-004 · xhs-zh-cn

- 改动　Page 2 (en, all platforms) reports &#x27;block child overflow: P&#x27; on the visual card whose block paragraph overflows. Shortened en.2.lead, en.2.1.text, and en.2.takeaway to single short lines while keeping the same numbers (3, 2, 1) and the one-to-one pairing meaning; zh-CN page 2 has no overflow and was left unchanged.
- 演算　3 apples and 2 pears: pair each pear with one apple to make 2 pairs; 1 apple remains, so 3 &gt; 2 and 2 &lt; 3. Practice: 4 circles and 4 squares pair one-to-one with none left, so 4 = 4.
- 另一次模型复核　配对页核算：3个苹果与2个梨最大一一配对后剩1个苹果，故3&gt;2、2&lt;3，结论成立。例题中3&gt;2、2&lt;3、2=2均正确；&gt;、&lt;的开闭方向口诀只用于严格大小比较，等量另用等号，边界情形处理正确。练习页上下两排各有4个图形，未提前写出符号；配对后无剩余，答案页给出4=4，与前页条件一致，无前页原样解答或条件偷换。中英文卡片的数量、符号、结论一致，MathML关系式及两排各4项均可核验，无单位问题。阅读稿新增的“剩1个故3&gt;2”和“均有伙伴时相等”分别由配对页、答案页的剩余物判断与逐项配成伙伴说明支撑，关键推理未遗失。gallery_alt所述3个圆点、2个方块配成2对并剩1个圆点，其数学关系同样为3&gt;2；未据此推断实际像素或几何。
- Skill 构建、DOM 边界、PNG 清单及 ZIP 校验通过。人工视觉检查 NOT_RUN。保留 reviewing。

## Pi 复核确认 · PRI-G01-S1-C01-004 · xhs-zh-cn

- 现状核对　队列仍标需要复核（历史异议：配对页 figure 号 object-pairing-3-2 原为苹果/梨，而正文与 gallery_alt 改成圆点/方块，图文对象无法确认一致）。当前 HEAD（80bff39621）已恢复卡片正文为苹果/梨：第2页 lead“3个苹果和2个梨先配对。”、caption“3个苹果，2个梨。”、block“有1个苹果没有配对，所以苹果多。”；note.html 内联 figure SVG 的 aria-label 明确为“3 个苹果与 2 个梨，2 条一对一连线，1 个苹果未配对”，与正文一致；插图归档 illustrations.json 的 fig-01.png 实际像素为 3 个圆点 + 2 个方块 + 2 条连线，其 alt 描述归档图自身，与卡片内联图分离。六版 build(content.json)==note.html，布局、通信、parity、PNG 清单与 ZIP 校验通过；tools/verify_repair_topic.py --allow-noop 输出 `"ok": true`，属待复核标签下的已修复项，无需再改内容。
- 演算　第2页：3 个苹果与 2 个梨一一配对，2 对成功，剩下 1 个苹果未配对，所以 3>2、苹果比梨多。第3页：3>2，2<3，2=2；开口朝大数，尖头朝小数，一样多用等号。第4/5页：两行各 4 个图形（4 个圆与 4 个正方形）一一配对无剩余，所以 4=4，填等号；练习页未提前给出答案。阅读稿仅保留配对与符号选择相关说明，无额外独有条件遗失。
- 独立复核　中英文六版结构、数值、MathML 与练习/答案链接一致；无 reading-edition 残留；不修改 publication.json（保持 reviewing）；人工视觉审查 NOT_RUN，现有 PNG 来自 Skill export.py。


## Snowball asset binding · f65476a642424fb8a925169162be4523

The preceding asset hashes identify historical revision `21bff2254b626bffcb78b72e0261e6b508e4464e`. The following digests identify this edition for the current review. Publication and human approval are unchanged.

- Content SHA-256: e1cd40e01a96f3d4aaf162be6d462adcea29078cbea729d6fab8a794ece18a63
- HTML SHA-256: 00c0344d8c4aae5011901dc860718ad4ae8de22f38889544c835f391ae13f682
- PNG manifest SHA-256: 5f61f3d19272b7dc43e21769e49b2c408a4c0fd59c373992d69099cfa74d2cd7


## Snowball · PRI-G01-S1-C01-004 · f65476a642424fb8a925169162be4523

For finite groups of sizes a and b, pair distinct objects across groups until one group is exhausted. Exactly min(a,b) pairs form. The remainders are a−min(a,b) and b−min(a,b). Thus the first group has extras exactly when a>b, the second exactly when a<b, and neither exactly when a=b. The fruit example gives two pairs and remainders (1,0), confirming 3>2 and 2<3. Two against two gives 2=2. Practice gives four pairs and remainders (0,0), so the unique correct sign is =. Independently checked all 121 ordered pairs of counts from 0 through 10 by repeated removal of one object from each group, obtaining 55 greater, 55 less and 11 equal cases. Boundary cases include (0,0), (0,10), (10,0) and (10,10). Stopping early would invalidate the inference from leftovers, and both languages explicitly require completing all possible pairs. Counts concern individual objects, independently of their physical size. No algebraic transformations or extraneous solutions arise.

Use the supported object-pairing-3-2 preset on the cover, ask which fruit is more numerous and state that pairing helps select the comparison sign. Preserve the original fruit example and independent four-versus-four practice.
Add short localized eyebrows to cards 2–5. On card 2 move the repeated numerical caption into the eyebrow to accommodate the extra heading line. Retain the diagram labels, original counts, practice linkage and mathematical displays.
Name one-to-one matching in the instructional heading and instruct learners to make all possible pairs before inspecting the extras. Preserve the three apples, two pears and one unmatched apple.
Use “More or less?” and “Try it” in the replacement cards.
Preserve the historical review and append verified current hashes with the prior commit.

Inspected all 30 original 1080×1440 portraits, six preview sheets containing 360×480 and 180×240 versions, and the standalone 720×160 gallery image at original and reduced scales. Page 1 has a recognizable headline, fruit diagram and comparison takeaway in every edition. Pages 1–2 show three apples, two pears and exactly two vertical connectors at SVG x=250 and 435, running from y=133 to 243. The third apple at x=620 has no connector. Its localized Unmatched/未配对 label is clear. The fruit outlines, row labels and connectors remain distinguishable at phone scale. Page 2's explanation fits on one line in both languages. Page 3's three relations, commas, inequality directions and equality bars are distinct. The English explanation wraps cleanly over two lines. Page 4 has four aligned columns centred near x=353,477,602,727. Page 5 repeats four complete columns near x=405,495,585,675 and displays an unobstructed 4=4. The takeaway rules sit close to the text but no obscured characters or collisions were observed. Ink-to-paper contrast is approximately 9.83:1, muted text 5.71:1 and green accent 5.31:1. The central square y=180–1259 retains every core heading. English heading ink spans y=269–355,244–302,244–317,244–317,248–302 respectively. Chinese spans y=272–381,245–316,245–316,245–316,244–316. The simulation excludes some supplementary text as expected under the title-only criterion. All original portraits retain their instructional content, headers, footers and counters without clipping. Every page shows the correct localized platform label and account: Douyin/抖音 上海初高中数学直通车 @emptyandbetter, WeChat/微信 上海初高中数学直通车 ID: emptyandbetter, Xiaohongshu/小红书 初高中数学 ID: 575281238. Counters run 01 / 05 through 05 / 05. The gallery shows three dots centred near x=200,360,520 above two squares, two short connectors and one unmatched dot. Its six archived copies are byte-identical.

Human visual review NOT_RUN. Publication unchanged.


## Snowball asset binding · 57d96d4b66b24353a374c4439d6ddc47

The preceding asset hashes identify historical revision `b83c459b7627acbdb21ab075b8ca3befefe86c89`. The following digests identify this edition for the current review. Publication and human approval are unchanged.

- Content SHA-256: e1cd40e01a96f3d4aaf162be6d462adcea29078cbea729d6fab8a794ece18a63
- HTML SHA-256: 56ac25d65e5c39ff7f969701f0b394dad32bda1592557c42211a663cc211e556
- PNG manifest SHA-256: ef771d88025888ec73025416a00c4438251c97cb3948b7e02730cb1cf104af04


## Snowball asset binding · e7ee0a9c32894adca2c4ee698ec425ef

The preceding asset hashes identify historical revision `d75e3582e3321201f844a599b1f172f0d684e969`. The following digests identify this edition for the current review. Publication and human approval are unchanged.

- Content SHA-256: e1cd40e01a96f3d4aaf162be6d462adcea29078cbea729d6fab8a794ece18a63
- HTML SHA-256: 9b6c19bf7a9e3c8b96ee60c2c50ecf44afbb95e846e816524a9a795017b7ca9f
- PNG manifest SHA-256: dd9ba9038d27dee5ce3cd3711bc3e1e7eec8409bc88447a4480eecb73fc89ef7


## Snowball · PRI-G01-S1-C01-004 · e7ee0a9c32894adca2c4ee698ec425ef

For finite sets A and B of sizes a and b, pair distinct elements until one side is exhausted: m = min(a,b) pairs form, leaving L_A = a-m = max(a-b,0) and L_B = b-m = max(b-a,0). Thus a>b exactly when L_A>0 and L_B=0; a<b exactly when L_B>0 and L_A=0; and a=b exactly when both leftovers are 0. Applied: a=3,b=2 gives m=2 and leftovers (1,0), so 3>2 and 2<3; a=b=2 gives (0,0), so 2=2; practice a=b=4 gives m=4 and leftovers (0,0), so the unique sign is '=' and 4=4. Independent exhaustive check over all 121 ordered pairs a,b in {0,...,10}: 55 have a>b, 55 have a<b, 11 have a=b; boundary cases (0,0), (0,10), (10,0), (10,10) agree. No lost or extraneous solution: the cards explicitly require pairing all possible objects, the equality case is separated from the inequality-direction mnemonic, and no units apply to discrete counts. Exact geometry: apples at cx=250,435,620, cy=100, r=30; pears at cx=250,435, cy=280; connectors at x=250,435 from y=133 to y=243; the third apple at x=620 has no connector and carries the Unmatched/未配对 label. Practice and answer MathML each show four circles over four squares; practice withholds the comparison sign while the next card gives 4=4; question_id cmp-equal-4 matches answer_to cmp-equal-4.

Replace the top-level English title with "More or less?" in all three English editions; keep all numbers, cards, layout and mathematical content unchanged.
Preserve the historical review and append verified current hashes with the prior commit.

From the 37 supplied image-only records (30 card PNGs, 6 preview sheets, 1 gallery image): all 30 full cards at 1080x1440 show sharp dark-green/cream type and shapes with strong contrast and no reported clipping, overlap, garbled characters, or missing footer; reduced phone/thumbnail views in the preview sheets remain legible. Pages 1-2 in every edition show three apples above two pears, exactly two vertical connectors and the third apple labelled Unmatched/未配对; page 2 body text fits without collision. Page 3 shows '3 > 2, 2 < 3, 2 = 2' clearly, with tight but unbroken comma spacing, plus readable Open/Equal/Read or Chinese equivalents. Page 4 shows four aligned circles above four aligned squares, no pre-printed sign, and clear prompt/block/takeaway text. Page 5 shows centered '4 = 4', four circles over four squares, and clear Match/Sign/Check sections. The six preview sheets (en-douyin-0, en-wechat-0, en-xiaohongshu-0, zh-CN-douyin-0, zh-CN-wechat-0, zh-CN-xiaohongshu-0) show all five cards and reduced repeats without cut-off text; sheet whitespace/gaps are composition, not card crop. Gallery fig-01 shows three circles in a row (left and middle green, right reddish-brown), two downward green arrows to two green squares, and no square under the third circle; shapes are clean and high-contrast with no text or footer. Footer accounts and sequential counters are visible and correct on every card and preview sheet. The center-square simulation checks only core-title retention; the supplied records/HTML manifest report one headline line and empty error/warning lists, and rendered-pixel inspection beyond the supplied records is not claimed.

Human visual review NOT_RUN. Publication unchanged.


## Snowball asset binding · c908d6ffcecc46e989a1256de629b9a4

The preceding asset hashes identify historical revision `0b5161b8ae5d3e609b2893d64a7c4fb284afecc4`. The following digests identify this edition for the current review. Publication and human approval are unchanged.

- Content SHA-256: e1cd40e01a96f3d4aaf162be6d462adcea29078cbea729d6fab8a794ece18a63
- HTML SHA-256: ef94aa2b779adb4758ca998e09668362aa38d2a61432397d67b5f2745ad5daff
- PNG manifest SHA-256: dd9ba9038d27dee5ce3cd3711bc3e1e7eec8409bc88447a4480eecb73fc89ef7


## Snowball asset binding · c29756384d254b219ddbd74ae3ff6827

The preceding asset hashes identify historical revision `4881a0f1fc9fdbd0230769f75cebed7c6e8dd532`. The following digests identify this edition for the current review. Publication and human approval are unchanged.

- Content SHA-256: 4b64c55b685b2b87101133a6019f8ce75eeb9920100c562af068bd2d2e589530
- HTML SHA-256: 27cf8248cee35db39ea3fcbdb49a0e58287144d09cbb68b2a2ee2b601ca78523
- PNG manifest SHA-256: 6645553d5ef063c09eaa597d9549eacf96aa126ec8cc15fe8814821ca84282cc


## Snowball · PRI-G01-S1-C01-004 · c29756384d254b219ddbd74ae3ff6827

General proof: for finite groups of sizes a and b, pairing distinct objects until one side is exhausted forms m = min(a,b) pairs, leaving L_A = a−min(a,b)=max(a−b,0) and L_B = b−min(a,b)=max(b−a,0). Hence a>b iff L_A>0,L_B=0; a<b iff L_B>0,L_A=0; a=b iff L_A=L_B=0. Fruit case (3,2): m=2, leftovers (1,0), so 3>2 and 2<3. Equality example 2=2 correct. Practice (4,4): m=4, leftovers (0,0), unique sign is '=', giving 4=4; card 4 withholds the sign and card 5 supplies it. Exhaustive count check over all 121 ordered pairs a,b in {0,...,10}: 55 greater, 55 less, 11 equal; boundary cases (0,0), (0,10), (10,0), (10,10) agree. No units apply to discrete counts; no lost or extraneous solutions; strict-inequality mnemonic is separated from the equality case. Exact SVG geometry in card SVGs: apples cx=250,435,620, cy=100, r=30; pears cx=250,435, cy=280; connectors x=250 and x=435 from y=133 to y=243; third apple x=620 has no connector and carries Unmatched/未配对 label at x=620,y=180. MathML on cards 4 and 5 each contains exactly four circle mtext cells in row 1 and four square mtext cells in row 2; card 4 has no comparison sign on the diagram. Practice/answer linkage is matching question_id=answer_to=cmp-equal-4. Alternative check: both language versions encode identical counts, relations, symbols and answer, so translation does not alter the mathematics.

Replace only en.5.cue 'Check' with 'Remember' and zh-CN.5.cue '检查' with '记住' via changes keys en.5.cue and zh-CN.5.cue across all six editions; keep the takeaway, answers, formula, layout, answer_to linkage, card count and platform footers unchanged.
Preserve the historical review and append verified current hashes with the prior commit.

Visual evidence comes from the 37 supplied split image-only records, not direct binary pixel reads. All 30 full-resolution card records were conclusive with defects=[]: pages 1–2 show three green apple/circle icons, two pear/teardrop shapes, exactly two vertical pairing connectors and the third apple labelled Unmatched/未配对; labels for apples/pears, counts 3 and 2, and the 1 unmatched item are legible and consistent in all six editions. Page 3 shows '3 > 2, 2 < 3, 2 = 2' in a pale-green rounded panel with readable commas, comparison directions and equality bars, plus Open/Equal/Read or 开口/等于/跟读 sections. Page 4 shows four dark circles above four aligned dark squares, counts matching 4 and 4, no pre-printed sign, with legible prompt, Match/Sign and 先配对/写符号 blocks. Page 5 shows centered '4 = 4', four circles above four aligned squares, Match/Sign/Remember or 配对/符号/记住 sections and readable takeaway. Across all 30 cards headers, titles, body text, diagrams, footers and counters are reported sharp, high-contrast, uncropped, non-overlapping and free of garbled glyphs; footer accounts and counters match platform and 01/05–05/05. The six preview sheets (en-douyin-0, en-wechat-0, en-xiaohongshu-0, zh-CN-douyin-0, zh-CN-wechat-0, zh-CN-xiaohongshu-0) show reduced phone/thumbnail repeats consistent with the standalone cards; sheet gutters/blank cells are composite artifacts and were used for orientation only. Gallery attachment 37 (candidate/en/douyin/figures/fig-01.png) is a wide short cream illustration with three horizontally arranged circles, the first two connected by short vertical lines to two green squares below, and a third reddish-brown circle with no square or connector; no text, no footer, clean contrast, no clipping. It is optional gallery-only archive enrichment absent from all cards; its alt text matches the visible dot/square diagram, and this differs intentionally from the card inline apple/pear figure. Center-square check: manifest records all pages as one headline line with no errors/warnings, and the supplied full-card observations plus CSS geometry place every cover/internal core title well inside y=180..1260; headers/footers/bottom takeaways may fall outside that simulation band without being card defects.

Human visual review NOT_RUN. Publication unchanged.
