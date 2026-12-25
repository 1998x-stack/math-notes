# Editorial revision: PRI-G01-S2-C02-003

Original diagonal card shows two comma-separated lists, not spatial diagonals. Replace with compact directional rows preserving numerical directions and boundary convention.

Edition: zh-CN/wechat

- Content SHA-256: a1642025395e92b6dfaa2bc39180a08abe2edac8542aed9564cc2a016fcc6841
- HTML SHA-256: 9f2d8bab9efdfdc942de16e9c08d94ed197b71a54d452a41b2a5488a7c516f9a
- PNG manifest SHA-256: f90369f70a51847959058b5846afe4f444bd9fed7478eaefff5514d6d6199d89
- Prior review SHA-256: 042933b17cf22c97347864219da47b33ce53f02420c4828a0daed19ce7db252c (historical only; available in Git)
- Schema, bilingual structure, communication and deterministic browser export: PASS.
- Independent math agent on revised assets: NOT_RUN. Editorial findings above are not human approval.
- Human visual and cross-edition visual review: NOT_RUN.
- Publication remains reviewing; math and visual pending.


## Pi 双语修订记录 · PRI-G01-S2-C02-003 · wechat-zh-cn

- 改动　第2页中文“行末20的十位不同”未说明与谁比较，英文“different tens”亦含混，改为明确比较19与20，并补出“同一列”；第3页英文遗漏“都”，改为“all have”；第5页英文 lead 的“then 47 and two down-right”语法不完整，区块“two more down-right”指代不清，改为补出 write 与 numbers；第6页英文 lead 未标方向，两个答案区块遗漏“都”，分别补为 down-right diagonal 与 both have。未改公式、题目、数字关系或页数。
- 演算　独立核验：35左为34、右为36、上为25、下为45；34、35、36十位均为3，25、35、45个位均为5。斜线12→23→34每次加11，20→29→38每次加9；它们均为真实相邻格。19与20相邻，十位分别为1和2，个位分别为9和0；19、29、39同列且个位均为9。练习47的四个邻格为46、48、37、57；右下依次为58、69，均满足每次加11，且未越界。
- 另一次模型复核　按“从1开始、每行10格”核算：20的十位为2，19的十位为1；19、29、39位于同一列，个位均为9。35的左、右、上、下分别为34、36、25、45，十位或个位的说明成立。斜向序列12→23→34每步加11；20→29→38每步加9，方向与变化量一致，且均在表内相邻。练习47的邻格为46、48、37、57，右下为58、69，均未越界或跨行。中英文结论、方向、边界条件及MathML中的箭头关系一致；阅读稿中的“1到100、每行10格、横向差1、竖向差10、只在有邻格时移动”等条件已在卡片或等价表述中保留。gallery_alt仅核对其说明中的3×3局部“横向差1、竖向差10”数学成立，不据此判断图形像素或几何。
- Skill 构建、DOM 边界、PNG 清单及 ZIP 校验通过。人工视觉检查 NOT_RUN。保留 reviewing。


## Pi 双语修订记录 · PRI-G01-S2-C02-003 · wechat-zh-cn

- 改动　第4页中文总结“不能跨行接到另一边”容易被理解为向下进入下一行也不允许，与同页向右下、向左下的示例冲突；实际要禁止的是绕过行边或表边。改为“斜线只找真实相邻格；不能从行的一边绕到另一边。”英文已明确为 wrap across row ends，无须改动。
- 演算　独立核对：35左34、右36（十位都是3），上25、下45（个位都是5）；12→23→34各加11，20→29→38各加9；47的邻格为46、48、37、57，向右下为47→58→69各加11，全部成立。
- 另一次模型复核　核对百数表每行10格：35的左、右、上、下分别为34、36、25、45，十位或个位判断均成立。斜向真实相邻格中，向右下每次加11（12→23→34），向左下每次加9（20→29→38），且不跨行绕接。练习47的四个邻格为46、48、37、57；向右下为47→58→69，每次加11；答案页结论与推导一致，且练习前页未原样给出47的答案。中英文条件、方向限定（仅在邻格存在时加1、加10或沿斜向移动）及结论一致；原稿斜线“不跨行接到另一边”的限定在阅读稿中保留。gallery_alt所述35周围3×3局部表横向差1、竖向差10在数学上成立。未发现实质缺陷。
- Skill 构建、DOM 边界、PNG 清单及 ZIP 校验通过。人工视觉检查 NOT_RUN。保留 reviewing。
