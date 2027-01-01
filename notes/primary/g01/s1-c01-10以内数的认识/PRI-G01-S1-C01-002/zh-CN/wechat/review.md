# Editorial revision: PRI-G01-S1-C01-002

Original card 03 contains font-rendered digits, not handwriting boxes or stroke diagrams. Clarify that the learner copies into their own exercise book with teacher guidance; distinguish digits 0–9 from two-digit number 10.

Edition: zh-CN/wechat

- Content SHA-256: 0aeb9e46aea593552ddd78eb2affa5a909b1d1005ca08d26045196e8ab98ddad
- HTML SHA-256: b6c39092d9407000dbb8fa891a284e805c84d1736f1d541b8de36c64fa0135d7
- PNG manifest SHA-256: 359fb8cae410b06cd7ed3caaa27ffdcaad6c7793cb537114cd03d35f018d7731
- Prior review SHA-256: aa856ce6251ebfdec7e47b243fa9e6963640666e35e12cdff4b0456cd69c1602 (historical only; available in Git)
- Schema, bilingual structure, communication and deterministic browser export: PASS.
- Independent math agent on revised assets: NOT_RUN. Editorial findings above are not human approval.
- Human visual and cross-edition visual review: NOT_RUN.
- Publication remains reviewing; math and visual pending.

## Pi 双语修订记录 · PRI-G01-S1-C01-002 · wechat-zh-cn

- 改动　解决历史异议：第2页补充“0也是计数起点”——lead 改为“空盒用0；尺子上的0是起点，不只是‘没有’。”，blocks 增加“0的含义：空盒用0；尺子上的0是起点。”和“数物体：三个物体用3；点数物体从1开始。”，takeaway 改为“0表示没有，也是数序的起点。”；第3—5页明确按教师示范材料处理并补上日字格与笔顺说明：第3页 lead“在日字格中按老师示范临写0、1、2、3。”、block“本页为教师示范页：在日字格内按笔顺临写。”、takeaway“看示范，注意日字格占位与起笔。”；第4页 lead“继续在日字格中临写4、5、6、7。”、block“教师示范笔顺后，在日字格中逐格临写。”、takeaway“本页供教师示范，按笔顺书写。”；第5页 lead“8、9和10：10由数字1和0组成，按顺序写。”、block“在日字格中按教师示范笔顺临写8、9、10。”、takeaway“教师示范页：10由2个数字组成。”；英文三页同步为 teacher demonstration page、number grid、stroke order 说明。第8页 takeaway 吸收阅读稿“数清再写数；0表示没有，10由1和0组成。”；封面新增“图 1｜空盒、3个点和10个点分别表示0、3、10。”并归档阅读稿附图（illustrations.json，sha256 608c98b7…），清除 text_only_cover。六版重新导出，布局、通信、parity、audit、PNG 清单与 ZIP 校验通过。
- 演算　空盒用0表示没有；尺子上的0是刻度起点（0,1,2,…），说明0在数序中也是起点，不只是“没有”。点数物体从1开始：3个点记为3；2×2方块共4个，记为4；8的后继是8+1=9；0到10的顺序为0,1,2,3,4,5,6,7,8,9,10；10由数字1和0组成（1在十位、0在个位），共有2个数字；0—9为一位数字。书写页明确为日字格教师示范页，笔顺跟教师示范在日字格中临写，不虚构具体笔画方向；三页与阅读稿、中英文条件一致。
- 独立复核　中英文六版结构、数值、公式与 MathML 一致；build(content.json)==note.html，无 reading-edition 残留；tools/verify_repair_topic.py PRI-G01-S1-C01-002 输出 `"ok": true`；DOM 布局、communication、parity、audit（无 text_only_cover）、PNG 清单与 ZIP 校验通过；illustrations.json 哈希与 figures/fig-01.png 一致；未改动 publication.json（保持 reviewing）；人工视觉审查 NOT_RUN，现有 PNG 来自 Skill export.py。


## Snowball asset binding · 0b0b5f2511674776beb1b1762102aba6

The preceding asset hashes identify historical revision `9792f49067d4d69b70b7de158d539fa34c271afd`. The following digests identify this edition for the current review. Publication and human approval are unchanged.

- Content SHA-256: f0da39c95935fed4c9991db912ab0976e10dce719ce6a41e391be45d1f74287a
- HTML SHA-256: 5380586f93e9e79e2b84cdee481332576360783f4ee21243fb1c5052cbc16a23
- PNG manifest SHA-256: 3def69951820d9bbb03ab539a4366c5f2c5e46ce8db8774cb534913005720348


## Snowball · PRI-G01-S1-C01-002 · 0b0b5f2511674776beb1b1762102aba6

Independent arithmetic: an empty collection has count 0; three distinct dots give 3; ten dots give 10. The listed sequence contains exactly 11 consecutive integers 0,1,2,3,4,5,6,7,8,9,10 with both endpoints 0 and 10 included. 10 = 1×10 + 0×1, so it is correctly described as a two-digit number formed in order from digits 1 and 0. The practice figure is a 2×2 array, so counting each square exactly once gives 4; the separate successor question has 8+1=9, and the answer card states both '4 squares' and 'after 8 comes 9', matching the displayed 4 and 9. No units are involved. Alternative checks: counting every square once vs recounting would violate the stated once-only method; 4 is the unique count for the displayed array, and 9 is the unique immediate successor of 8 in the displayed 0–10 sequence. Boundary/degeneracy checks find no omitted or extra cases on these cards. The 4-square graphic is not a mismatch: it answers the first part of a two-part prompt, while 'what comes after 8' is independent of the number of squares.

Remove the absent-figure reference from the cover text in both languages: replace the lead's '看图' with direct prose describing the empty box, three dots and ten dots, and replace the block title '图 1'/'Fig. 1' with a quantity/number label; keep the stated 0, 3 and 10 mapping unchanged.
Clarify in cards 3-5 that the page shows digit shapes only and that the learner copies them in the 日字格/number grid of their own exercise book following the teacher's demonstrated stroke order, removing any implication that a grid or stroke demonstration is displayed on-card; state in card 5 that 10 is a two-digit number made of digits 1 and 0.
Preserve the historical review and append verified current hashes with the prior commit.

Split image records cover every card at full and phone scales plus preview sheets and the gallery figure. Card 01 across platforms shows clear headers, title 'Numbers 0–10'/'认识0–10', lead and quantities block, green Goal/学习目标 rule, and correct footer/counter 01/08 with no collision or clipping. Card 02 shows all eleven numerals 0–10 in two rows, 'Meaning of 0'/'0的含义', 'Counting'/'数物体', Notice/观察, and 02/08 cleanly. Cards 03–05 show centered 0–3, 4–7, and 8,9,10 digit bands respectively, writing-practice text, Notice/观察, and counters 03/08–05/08 without overlap. Card 06 shows exactly three dark dots matching the written 3, with Try the method/跟着做 and 06/08. Card 07 shows four evenly spaced dark squares in a 2×2 panel, dashed divider, prompt and Try first/先自己做, with generous blank space and 07/08. Card 08 shows '4  9' and the stated 4 squares/9 answers, Check/核对 text and 08/08. On all platforms the footers are fully present and legible, including the Chinese account names; dark-green text on cream and pale-green panels has strong contrast; no card record reports collisions, clipping, cut glyphs, or counter errors. The gallery figure shows empty, three-dot, and two-row ten-dot boxes labelled 0, 3, 10 with legible labels and no clipping. Contact-sheet thumbnails are small by composite layout only; the full-size cards and phone-scale renders are clean. Per-image records support no defect on either of the two contested points; I did not perform direct pixel measurements.

Human visual review NOT_RUN. Publication unchanged.


## Snowball asset binding · 29ce2f4841d9407591377cdd4f7aa3f4

The preceding asset hashes identify historical revision `bde0170f073568f3e823124983414c4685dbf8d3`. The following digests identify this edition for the current review. Publication and human approval are unchanged.

- Content SHA-256: f0da39c95935fed4c9991db912ab0976e10dce719ce6a41e391be45d1f74287a
- HTML SHA-256: 57307cb87fbec0abff2c6a60b2624fcc639ef510ec0ac848b31efbef10b094e7
- PNG manifest SHA-256: 3def69951820d9bbb03ab539a4366c5f2c5e46ce8db8774cb534913005720348
