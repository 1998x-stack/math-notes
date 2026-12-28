# Editorial revision: PRI-G01-S1-C01-004

Original zh-CN and en/xiaohongshu card 02 PNGs showed three apples and two pears correctly. Clarify one unmatched apple (not removed) and replace ambiguous English 'check left' with explicit unmatched-object language.

Edition: zh-CN/wechat

- Content SHA-256: c0ab118ce22e3db11858f7d185d6ba5a5bb1fe94c9079428435873f5bc986bea
- HTML SHA-256: 822f63d84da8051ac6303d6a99d9a4fdf6c190bd8a6b2db840863d6c2930ce37
- PNG manifest SHA-256: 4813b080c48c0f94b44f1a2ee0218d499de6199626f8df4f45b6a9e3b85010c3
- Prior review SHA-256: d1e69e1522782b3f729b738fe8e7cdd87caa3dc62846aa87e51589dcd40fd42e (historical only; available in Git)
- Schema, bilingual structure, communication and deterministic browser export: PASS.
- Independent math agent on revised assets: NOT_RUN. Editorial findings above are not human approval.
- Human visual and cross-edition visual review: NOT_RUN.
- Publication remains reviewing; math and visual pending.


## Pi 双语修订记录 · PRI-G01-S1-C01-004 · wechat-zh-cn

- 改动　Page 2 (en, all platforms) reports &#x27;block child overflow: P&#x27; on the visual card whose block paragraph overflows. Shortened en.2.lead, en.2.1.text, and en.2.takeaway to single short lines while keeping the same numbers (3, 2, 1) and the one-to-one pairing meaning; zh-CN page 2 has no overflow and was left unchanged.
- 演算　3 apples and 2 pears: pair each pear with one apple to make 2 pairs; 1 apple remains, so 3 &gt; 2 and 2 &lt; 3. Practice: 4 circles and 4 squares pair one-to-one with none left, so 4 = 4.
- 另一次模型复核　配对页核算：3个苹果与2个梨最大一一配对后剩1个苹果，故3&gt;2、2&lt;3，结论成立。例题中3&gt;2、2&lt;3、2=2均正确；&gt;、&lt;的开闭方向口诀只用于严格大小比较，等量另用等号，边界情形处理正确。练习页上下两排各有4个图形，未提前写出符号；配对后无剩余，答案页给出4=4，与前页条件一致，无前页原样解答或条件偷换。中英文卡片的数量、符号、结论一致，MathML关系式及两排各4项均可核验，无单位问题。阅读稿新增的“剩1个故3&gt;2”和“均有伙伴时相等”分别由配对页、答案页的剩余物判断与逐项配成伙伴说明支撑，关键推理未遗失。gallery_alt所述3个圆点、2个方块配成2对并剩1个圆点，其数学关系同样为3&gt;2；未据此推断实际像素或几何。
- Skill 构建、DOM 边界、PNG 清单及 ZIP 校验通过。人工视觉检查 NOT_RUN。保留 reviewing。

## Pi 复核确认 · PRI-G01-S1-C01-004 · wechat-zh-cn

- 现状核对　队列仍标需要复核（历史异议：配对页 figure 号 object-pairing-3-2 原为苹果/梨，而正文与 gallery_alt 改成圆点/方块，图文对象无法确认一致）。当前 HEAD（80bff39621）已恢复卡片正文为苹果/梨：第2页 lead“3个苹果和2个梨先配对。”、caption“3个苹果，2个梨。”、block“有1个苹果没有配对，所以苹果多。”；note.html 内联 figure SVG 的 aria-label 明确为“3 个苹果与 2 个梨，2 条一对一连线，1 个苹果未配对”，与正文一致；插图归档 illustrations.json 的 fig-01.png 实际像素为 3 个圆点 + 2 个方块 + 2 条连线，其 alt 描述归档图自身，与卡片内联图分离。六版 build(content.json)==note.html，布局、通信、parity、PNG 清单与 ZIP 校验通过；tools/verify_repair_topic.py --allow-noop 输出 `"ok": true`，属待复核标签下的已修复项，无需再改内容。
- 演算　第2页：3 个苹果与 2 个梨一一配对，2 对成功，剩下 1 个苹果未配对，所以 3>2、苹果比梨多。第3页：3>2，2<3，2=2；开口朝大数，尖头朝小数，一样多用等号。第4/5页：两行各 4 个图形（4 个圆与 4 个正方形）一一配对无剩余，所以 4=4，填等号；练习页未提前给出答案。阅读稿仅保留配对与符号选择相关说明，无额外独有条件遗失。
- 独立复核　中英文六版结构、数值、MathML 与练习/答案链接一致；无 reading-edition 残留；不修改 publication.json（保持 reviewing）；人工视觉审查 NOT_RUN，现有 PNG 来自 Skill export.py。
