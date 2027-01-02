# Editorial revision: PRI-G01-S2-C02-003

Original diagonal card shows two comma-separated lists, not spatial diagonals. Replace with compact directional rows preserving numerical directions and boundary convention.

Edition: zh-CN/douyin

- Content SHA-256: 1bfb4be61b45a68644608dd6af31313100121cc1ae6327b8b4b3a13d5444c8c6
- HTML SHA-256: a25ce0a15d92e4b92d87e386c40eefa48df608520a5bc64a3bac49c0c404d611
- PNG manifest SHA-256: aa1ea888057b8a248d5b578b2933423dba8aff88e1f3c6efde58b0a997790da3
- Prior review SHA-256: e1486e236112e55d1ae93e7a765046a9dbb84d6de953dc06189dd217ba442617 (historical only; available in Git)
- Schema, bilingual structure, communication and deterministic browser export: PASS.
- Independent math agent on revised assets: NOT_RUN. Editorial findings above are not human approval.
- Human visual and cross-edition visual review: NOT_RUN.
- Publication remains reviewing; math and visual pending.


## Pi 双语修订记录 · PRI-G01-S2-C02-003 · douyin-zh-cn

- 改动　第2页中文“行末20的十位不同”未说明与谁比较，英文“different tens”亦含混，改为明确比较19与20，并补出“同一列”；第3页英文遗漏“都”，改为“all have”；第5页英文 lead 的“then 47 and two down-right”语法不完整，区块“two more down-right”指代不清，改为补出 write 与 numbers；第6页英文 lead 未标方向，两个答案区块遗漏“都”，分别补为 down-right diagonal 与 both have。未改公式、题目、数字关系或页数。
- 演算　独立核验：35左为34、右为36、上为25、下为45；34、35、36十位均为3，25、35、45个位均为5。斜线12→23→34每次加11，20→29→38每次加9；它们均为真实相邻格。19与20相邻，十位分别为1和2，个位分别为9和0；19、29、39同列且个位均为9。练习47的四个邻格为46、48、37、57；右下依次为58、69，均满足每次加11，且未越界。
- 另一次模型复核　按“从1开始、每行10格”核算：20的十位为2，19的十位为1；19、29、39位于同一列，个位均为9。35的左、右、上、下分别为34、36、25、45，十位或个位的说明成立。斜向序列12→23→34每步加11；20→29→38每步加9，方向与变化量一致，且均在表内相邻。练习47的邻格为46、48、37、57，右下为58、69，均未越界或跨行。中英文结论、方向、边界条件及MathML中的箭头关系一致；阅读稿中的“1到100、每行10格、横向差1、竖向差10、只在有邻格时移动”等条件已在卡片或等价表述中保留。gallery_alt仅核对其说明中的3×3局部“横向差1、竖向差10”数学成立，不据此判断图形像素或几何。
- Skill 构建、DOM 边界、PNG 清单及 ZIP 校验通过。人工视觉检查 NOT_RUN。保留 reviewing。


## Pi 双语修订记录 · PRI-G01-S2-C02-003 · douyin-zh-cn

- 改动　第4页中文总结“不能跨行接到另一边”容易被理解为向下进入下一行也不允许，与同页向右下、向左下的示例冲突；实际要禁止的是绕过行边或表边。改为“斜线只找真实相邻格；不能从行的一边绕到另一边。”英文已明确为 wrap across row ends，无须改动。
- 演算　独立核对：35左34、右36（十位都是3），上25、下45（个位都是5）；12→23→34各加11，20→29→38各加9；47的邻格为46、48、37、57，向右下为47→58→69各加11，全部成立。
- 另一次模型复核　核对百数表每行10格：35的左、右、上、下分别为34、36、25、45，十位或个位判断均成立。斜向真实相邻格中，向右下每次加11（12→23→34），向左下每次加9（20→29→38），且不跨行绕接。练习47的四个邻格为46、48、37、57；向右下为47→58→69，每次加11；答案页结论与推导一致，且练习前页未原样给出47的答案。中英文条件、方向限定（仅在邻格存在时加1、加10或沿斜向移动）及结论一致；原稿斜线“不跨行接到另一边”的限定在阅读稿中保留。gallery_alt所述35周围3×3局部表横向差1、竖向差10在数学上成立。未发现实质缺陷。
- Skill 构建、DOM 边界、PNG 清单及 ZIP 校验通过。人工视觉检查 NOT_RUN。保留 reviewing。


## Snowball asset binding · 1ff83032ad3045ac904e0cb962fa61f5

The preceding asset hashes identify historical revision `19ab503b6990448534115f66361a56c2ce06be79`. The following digests identify this edition for the current review. Publication and human approval are unchanged.

- Content SHA-256: 5bc84b052132d62886670184a995d968fb1fb3cc28da91141d80ba9c623b0882
- HTML SHA-256: f4c69637dec60eab432759d6030f0376da8a0bf66d5fb4620e22fac10d5c57bf
- PNG manifest SHA-256: b9fbbf73fdd14d5dcbdd9974fffd598e82c4fb591f19efff8467d544304945b6


## Snowball · PRI-G01-S2-C02-003 · 1ff83032ad3045ac904e0cb962fa61f5

Model the hundred chart by n=10(r-1)+c with 1<=r,c<=10: right n+1 if c<=9, left n-1 if c>=2, down n+10 if r<=9, up n-10 if r>=2, down-right n+11 if c<=9 and r<=9, down-left n+9 if c>=2 and r<=9. Check: 18/19/20;28/29/30;38/39/40 has +1 across and +10 down; 20 has tens 2 vs 19 tens 1, and 19/29/39 share column 9 with ones digit 9. 35 is at (r4,c5): left 34, right 36, above 25, below 45; 34/35/36 have tens digit 3 and 25/35/45 ones digit 5. 12(r2,c2)->23(r3,c3)->34(r4,c4) adds 11 each step; 20(r2,c10)->29(r3,c9)->38(r4,c8) adds 9 each step. 47(r5,c7): neighbours 46,48,37,57; down-right sequence 47(r5,c7)->58(r6,c8)->69(r7,c9), each +11; 46/48 have tens digit 4 and 37/57 ones digit 7. Boundary checks: 20 down-right would require c=11, so wrapping to 21 is not a down-right neighbour; 100 right/down and 91 down-left likewise fail the existence condition, matching 'check the neighbouring cell exists' and 'do not wrap'. Every value is within 1..100, all neighbours are unique, and there are no lost/extraneous solutions, units, or equality cases. Practice q1 is on card 5 and answered immediately on card 6 via answer_to q1; cards 1-5 do not display the answer values 46,48,37,57,58,69.

Set en.title and en.1.title to 'Hundred chart' using changes en.title and en.1.title in all three English editions; rebuild HTML from the repaired content. Leave all Chinese text, numbers, notation, card structure and lesson content unchanged, and do not edit frozen publication.json.
Preserve the historical review and append verified current hashes with the prior commit.

From the 43 supplied per-image records: all 36 full-resolution 1080x1440 cards show dark green text on cream, strong contrast, legible labels at full and phone scale, and no reported clipping, overlap, collision, garbled glyphs, or cut-off text. Card 01: header, eyebrow, title, subtitle and bottom Check direction/先看方向 takeaway are visible; the cover has a large intentional mid-section gap (manifest warning maxGap 536 English/658 Chinese) without collision. Card 02: rounded pale-green 3x3 grid 18 19 20 / 28 29 30 / 38 39 40 and Observe/观察 text are aligned and unclipped. Card 03: Across/横看 34-36 and Down/竖看 25-45 blocks are legible; accent rule/bar do not collide, and Chinese 反向减。 wraps cleanly. Card 04: both arrow rows 12↘23↘34 and 20↙29↙38 render clearly with +11/+9 sections and no collision. Card 05: Neighbours/Diagonal blocks, dashed divider and answer-next-page cue are fully visible; the down-/right. hyphen wrap is normal and no answer is shown. Card 06: answer lines 46,48,37,57 and 47→58→69, sections and Check directions/核对方向 takeaway are uncropped. Footers are fully visible and platform-exact on every card (Douyin @emptyandbetter, WeChat ID: emptyandbetter, Xiaohongshu ID: 575281238, plus Chinese 抖音/微信/小红书 equivalents), with matching 01/06-06/06 counters. CSS geometry: 1080x1440; title top is about y=180 on internal cards and y=254 on covers, within y=180..1260; bottom takeaways may extend outside the center-square simulation but are fully visible on the cards, so there is no clip or overlap. The six preview sheets are orientation-only downscaled aids and add no corroborated card defect. Gallery fig-01 is a clean 3x3 grid 24 25 26 / 34 35 36 / 44 45 46 with centered 35 in dark-green fill and light digits, reported readable; it is absent from every note.html/card (no img/svg/figure) and is optional archive enrichment.

Human visual review NOT_RUN. Publication unchanged.
