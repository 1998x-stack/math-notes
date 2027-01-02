# Editorial revision: PRI-G01-S1-C01-001

Original zh-CN/xiaohongshu cover PNG had a 525px inter-section gap per manifest. Replace the abstract sequence with ten counters, each paired with its number in two rows of five. This is a proposed composition repair; inspect the newly exported cover before claiming visual improvement.

Edition: zh-CN/douyin

- Content SHA-256: 79bf8a28c6b1e1c6e3d2adc9476723ebc79ea66da8db006f6a1d68c7c8c5515d
- HTML SHA-256: f535b5f8b8213ef094f68825ba14b61cb9f36678e8110daa00d7a453d74f4945
- PNG manifest SHA-256: 0020292e214cb0276befbe2f692d692413ca444299ee79bdcd41444be3be78c6
- Prior review SHA-256: 62c2b81a2cbac176880db1aa0533cb830edee26a59f15d473a03036fc62b6143 (historical only; available in Git)
- Schema, bilingual structure, communication and deterministic browser export: PASS.
- Independent math agent on revised assets: NOT_RUN. Editorial findings above are not human approval.
- Human visual and cross-edition visual review: NOT_RUN.
- Publication remains reviewing; math and visual pending.


## Pi 双语修订记录 · PRI-G01-S1-C01-001 · douyin-zh-cn

- 改动　第2页“一一对应”的原结论只说明每个物体配一个数，未排除两个物体共用同一个数，概念不完整；改为物体与数双向各配一个。第5页的引导语、要点和提示语三处重复“指一个，数一个；别漏掉”；现将引导语改为“每个点代表一颗星星，数一数”，计数方法仍保留在要点与提示中，且不泄露答案。
- 演算　逐页核验：封面两行各5个点，5+5=10，标号1到10；第2页5个点标1到5，没有重复；第3页4个点对应1到4；第4页2×3=6个点，逐个点数得6；第5页8个点，练习页未给出答案；第6页1到8共8个，与第5页一致。第2页修改后的结论同时说明每个物体和每个数都只用一次；第5页只删除重复提示，保留计数方法。
- 另一次模型复核　逐页核算：封面 2×5 共 10 个点并依次标 1–10；一一对应页有 5 个点，配 1–5，每个点与每个所用的数各对应一次；数到最后一个数页有 4 个点、数列 1,2,3,4，结论为 4；例题有 2×3 共 6 个点，点数 1–6，结论 6；练习页有 8 个点，问共有几颗星，前页没有原样给出该题答案，反馈页逐数 1–8 得 8，正确。中英文数量、答案、术语及单位无冲突。对照原题，练习页导语删去了“指一个，数一个；别漏掉”，但 takeaway 和 cue 仍保留“从左到右，指一个，数一个；一个也不漏”，关键方法未遗失；一一对应页补充“每个数只配一个物体”，与图中所用 1–5 及计数语境一致。阅读稿独有的“例如5个点依次配1–5”及“最后一个数就是总数”等说明，在公式、讲解或结论中均有对应。gallery_alt 所述“十个圆点依次标1至10”与封面 MathML 的十个编号点在数学内容上相符；未据此确认像素或实际排布外观。未发现实质缺陷。
- Skill 构建、DOM 边界、PNG 清单及 ZIP 校验通过。人工视觉检查 NOT_RUN。保留 reviewing。


## Pi 双语修订记录 · PRI-G01-S1-C01-001 · douyin-zh-cn

- 改动　第 3 页中英文 takeaway 只写“全部数完 / After counting every object”，缺少“每物只数一次、不遗漏”这一必要条件，存在重复点数仍称“数完”的反例。两语同步改为明确该条件后再断言最后一个数为总数；公式、数字序列、页数均未改动，其余页面无关键缺陷。
- 演算　4 个点若数成 1,2,3,4,5（重复数了一个点），每个点都数到过，但最后一个数是 5 而不是 4；所以只写“全部数完”不充分，必须从 1 起、每个物体只数一次且不遗漏，最后说出的数才是总数。练习页 8 个点按此规则数到 1,2,3,4,5,6,7,8，最后一个数为 8，与反馈页答案 8 一致；练习页本身未给出 8，不泄题。
- 另一次模型复核　逐页核算：封面为2行×5列共10个点，依次标1—10，结语“一共有10个点”正确；一一对应页5个点各配1—5，方法“不重复、不遗漏”正确；方法页4个点依次对应1、2、3、4，故最后数到4即总数4；例题为2行×3列共6个点（代表6个苹果），点数1—6、总数6正确；练习页8个点且未在前页给出答案，提问“一共有几颗星”无偷换条件；反馈页给出1—8并答8颗，与8个点一致，检查条件仍为每个点只数一次、不重复不遗漏。中英文标题、点数序列、结论、适用条件（从1顺序点数、每个物体一次且全部数到、最后数为总量）一致，无单位问题。原稿方法页结论较简略，改写后补充了“每个物体只数一次、不遗漏”的条件，关键推理未遗失。阅读稿字段为空，无额外独有讲解可遗失；gallery_alt数学内容仅为十个点标1—10，与封面数量一致。未发现实质数学缺陷。
- Skill 构建、DOM 边界、PNG 清单及 ZIP 校验通过。人工视觉检查 NOT_RUN。保留 reviewing。


## Snowball asset binding · 01562dbef3d54b3a9fdbf3dfe3c5ab94

The preceding asset hashes identify historical revision `678289d337ec130411ff9f640e1b9464a6d7a684`. The following digests identify this edition for the current review. Publication and human approval are unchanged.

- Content SHA-256: b9699aaedba9b23ccc2f39f354cdc8de38d2553f4e63a7a22a7826eb9041bf08
- HTML SHA-256: 9c17f1482f657f34752d0b21412bcab2d2c7b176ae0eaf0b3ce14cd3885ac090
- PNG manifest SHA-256: 3c9a8b115dbb381e1cb4299585f4bce5c02e99ff79a29dc4bad46ab2af40c7d3


## Snowball · PRI-G01-S1-C01-001 · 01562dbef3d54b3a9fdbf3dfe3c5ab94

Independent counting checks: cards use 10, 5, 4, 6, 8, and 8 objects respectively. Card 1: two rows of five satisfy 2×5=10 and the labels 1–10 form a bijection with the ten dots. Card 2: five dots and five distinct labels 1–5 satisfy both stated directions (each object gets one number; each number gets one object), excluding duplicate use of a label. Card 3: starting at 1, giving each of four objects exactly one successive label, and skipping none makes the last label 4, equal to the object count; if one dot is recounted as 5, all objects have been visited but the last number is 5≠4, confirming the once-only/no-skip condition is needed. Card 4: 2×3=6, matching sequence 1–6 and total 6. Card 5: eight dots, question asks the count without printing 8 as the answer; card 6 immediately follows with question_id='count-8' and answer_to='count-8', counts 1–8, and answers 8. Card 6's 'each object once' excludes repeats, and 'each object' covers all objects, so no lost or extraneous solutions. No domain/equality/degeneracy issue arises beyond this finite counting model; zero is not claimed. Exact HTML footers match the platform profiles, including brand-name 32px after the V4 CSS rule.

Replace en.6.lead with "After counting each object once, the last number is the total." and zh-CN.6.lead with "每个物体只数一次，最后一个数就是总数。".
Use sentence-case card titles: "Count them: how many?", "One-to-one matching", "Count to the last number", "Example: count the apples", "Try it: count the stars", "Feedback: 8 stars".
Replace the top-level English title with "Count them" in all three English editions; keep all numbers, cards, layout and mathematical content unchanged.
Preserve the historical review and append verified current hashes with the prior commit.

Using the supplied 43-image split-pass records: EN Douyin, WeChat and Xiaohongshu cards 01–06 show cream/green high-contrast text, clean headers, legible titles/subtext, and exact dot counts 10 (2×5, labels 1–10), 5 (labels 1–5), 4→1,2,3,4, 6 (2×3), 8, and 8→8. Footers show respectively 'Douyin 上海初高中数学直通车 @emptyandbetter', 'WeChat 上海初高中数学直通车 ID: emptyandbetter', and 'Xiaohongshu 初高中数学 ID: 575281238', with counters 01/06–06/06; no collisions, clipping or missing glyphs reported. EN preview sheets repeat the cards and thumbnails consistently, with only sheet-composition white space. ZH Douyin, WeChat and Xiaohongshu show the same counts/labels and headers '小学数学 · 一年级上册'/'小学 · 数学笔记'; footers are '抖音 上海初高中数学直通车 @emptyandbetter', '微信 上海初高中数学直通车 ID: emptyandbetter', and '小红书 初高中数学 ID: 575281238'; Chinese wraps, including '体。' on card 2 and long card 3/6 takeaway lines, are reported complete and unclipped. ZH preview sheets likewise repeat all six cards consistently. Gallery fig-01 shows one row of ten dots labeled 1–10 on cream with no headings/footer and no crop. Record 35 alone alleged a duplicated '数学' in ZH Xiaohongshu card 01's footer, but this is refuted by exact candidate HTML ('小红书' + '初高中数学' + 'ID: 575281238' in three spans), CSS that only adds spacing and creates no pseudo-content, and the same card in the preview-sheet record plus cards 02–06 all showing the correct footer. Manifest status is PASS with errors=[]; the sole warning is the ZH cover 313px inter-section gap, which is spacing rather than clipping. Headlines are 1–2 lines and the core titles remain within the documented central-square criterion; any square-crop omission of footer/bottom content is allowed and no record reports actual cut-off, overlap or collision.

Human visual review NOT_RUN. Publication unchanged.


## Snowball asset binding · 28895258a9fb4373b0e55028550e6abd

The preceding asset hashes identify historical revision `7bbbbe74b116f7d1483bfc9b5e5284a43747d88f`. The following digests identify this edition for the current review. Publication and human approval are unchanged.

- Content SHA-256: a845a718ebf79dcd9efec969ed2e3e64ed95f34a266b325c36258638435ea49a
- HTML SHA-256: 2a14f14a12f8b25f68e37359d68fef383d6d7d184b25340138e3eb16f35c276f
- PNG manifest SHA-256: 4b4bcb80460a6b5b54fc26f88c21376b3d332a76a42ea1dbdad7d88d49a9103c


## Snowball · PRI-G01-S1-C01-001 · 28895258a9fb4373b0e55028550e6abd

Independent finite-counting check across all six editions: card 1 has 2 rows x 5 dots = 10 dots with labels 1-10, a bijection between the 10 dot positions and {1,...,10}; card 2 has 5 dots uniquely paired with 1-5, satisfying both directions of one-to-one matching; card 3 has 4 dots, sequence (1,2,3,4), and last number 4 = object count, with the lead requiring order starting at 1; card 4 has 2 x 3 = 6 dots, sequence 1-6, and total 6; card 5 has 8 dots and asks for the count without printing 8 as an answer (question_id 'count-8'); card 6 has 8 dots, arrow to 8, sequence 1-8, answer 8, and answer_to 'count-8' immediately after card 5. Alternative checks: repeating one dot on the 4-dot card while claiming all objects were visited would end at 5 != 4, and on the 8-dot practice card would end at 9 != 8; skipping one dot would end at 3 or 7 respectively, proving the once-only/no-skip conditions are necessary and sufficient for the stated last-number total. Distinct labels 1-5 on card 2 exclude duplicate-number pairing, and 10 is the stated upper boundary of the unit 'Numbers to 10' while zero is not claimed. No units, equalities, degenerate geometry, or lost/extraneous solutions arise in this finite counting model.

Replace only en.6.cue with 'Method' and zh-CN.6.cue with '方法' via changes keys en.6.cue and zh-CN.6.cue across all editions; keep title, lead, formula, block headings and text, takeaway text, answer linkage count-8, layout and card count unchanged.
Preserve the historical review and append verified current hashes with the prior commit.

Using the supplied split-pass records, all 36 full-resolution cards report cream backgrounds, dark-green high-contrast text, sharp Chinese glyphs, and no collisions, overlaps, clipping, or garbled characters. Card 01: two rows of five dots correctly labeled 1-10 under each dot. Card 02: five dots in one row correctly labeled 1-5; Chinese concluding sentence wraps with '体。' fully visible above the footer. Card 03: four dots -> '1, 2, 3, 4' with matching total 4. Card 04: six dots in a 2x3 grid matching sequence 1-6 and total 6. Card 05: a single row of exactly 8 dots for the unanswered question, with no printed 8. Card 06: exactly 8 dots -> 8 and answer sequence 1-8. English Douyin/WeChat/Xiaohongshu footers are respectively 'Douyin 上海初高中数学直通车 @emptyandbetter', 'WeChat 上海初高中数学直通车 ID: emptyandbetter', and 'Xiaohongshu 初高中数学 ID: 575281238'; Chinese footers are '抖音 上海初高中数学直通车 @emptyandbetter', '微信 上海初高中数学直通车 ID: emptyandbetter', and '小红书 初高中数学 ID: 575281238'; all records report complete account text and 01/06-06/06 counters. Exact candidate HTML uses three separate footer spans ('小红书', '初高中数学', 'ID: 575281238') with no pseudo-content, so there is no duplicated '数学'. Preview sheets are orientation aids only; one downscaled Chinese sheet record miscounted a thumbnail as seven stars, refuted by all full-resolution card records and the eight-dot MathML/HTML. Gallery fig-01 shows one row of ten dots labeled 1-10 on cream with no headings or footer and no crop; it is not referenced by any card.

Human visual review NOT_RUN. Publication unchanged.


## Snowball asset binding · cdc3b701e8cd4ec8b732a380604ad8d6

The preceding asset hashes identify historical revision `072d9f8d891180497ff375e8b9009476455e090e`. The following digests identify this edition for the current review. Publication and human approval are unchanged.

- Content SHA-256: 6c903c9a70390f06dacd7a378bf8de21b595c035a0e421467f01fd8e9810e76b
- HTML SHA-256: 3704e11b39d45dc055a78a5e4d31e0ac4696c1eac5728bf57c366f5faa8abe37
- PNG manifest SHA-256: de86c2e20b9735405054749447ca7aaf0578389ce4663c516035a6032eac1fe4


## Snowball · PRI-G01-S1-C01-001 · cdc3b701e8cd4ec8b732a380604ad8d6

Finite counting checks across all six editions: card 1 has 2×5=10 distinct dots bijectively labeled 1–10; card 2 has 5 distinct dots bijectively labeled 1–5, satisfying both directions of one-to-one matching (a duplicate label would leave some label unused and violate the second direction); card 3 starts at 1 and assigns each of 4 dots one successive label without skips, giving 1,2,3,4 and last number 4=total (recounting one dot gives 5≠4; skipping one leaves a dot unlabeled and cannot reach 4); card 4 has 2×3=6 dots, sequence 1–6, total 6; card 5 has exactly 8 dots and asks for the count without printing 8, with question_id count-8; card 6 immediately follows with answer_to count-8, counts 1–8, and answers 8. Recounting one of 8 would give 9≠8; skipping one would give 7≠8 or an unlabeled dot. All counts 4,5,6,8,10 lie within the stated Numbers to 10 scope; zero is not claimed. No unit mismatch or lost/extraneous-solution case arises in this finite-counting model.

Replace only en.1.cue 'Today's goal' with 'Key rule' and zh-CN.1.cue '今天目标' with '关键规则' via changes keys en.1.cue and zh-CN.1.cue across all six editions; keep title, lead, formula, takeaway text, block headings/text, layout, card count, practice/answer linkage count-8, platform footers and all other cards unchanged.
Preserve the historical review and append verified current hashes with the prior commit.

Supplied full-resolution records for all 36 cards report cream backgrounds, dark-green high-contrast text, sharp English/Chinese glyphs, and no collisions, overlaps, garbled characters, or clipping. Card 01: two rows of five dots with labels 1–10 correctly centered and matched (EN/ZH, all platforms). Card 02: pale-green panel with five dots and labels 1–5, aligned; Chinese takeaway wraps cleanly including 体。 above the footer. Card 03: four dots, arrow, and 1,2,3,4 with Total 4 / 总数 4. Card 04: six dots in 2×3 grid, Count/total 6 / 点数与总数 6. Card 05: one row of exactly 8 dots, Question / 问题 asking the count with no printed 8 answer. Card 06: eight dots, arrow, numeral 8, answer sequence 1–8 and 8 stars / 8 颗, with Check/Method blocks. Platform footers and page counters are fully legible on every full-resolution card. Preview-sheet records show consistent six-card layouts; two preview-only records miscount card 5 as 7 dots, contradicted by all full-resolution records and the eight-dot MathML/HTML, so this is a downscaled-sheet artifact. Gallery-only fig-01 shows ten dots in one row labeled 1–10, sharp and uncropped, but is not referenced by any card. Core titles remain visible and unclipped in all full-resolution records; no supplied crop measurement contradicts the documented center-square criterion, and permitted omission of footer/bottom takeaway in a square crop is not a card defect.

Human visual review NOT_RUN. Publication unchanged.
