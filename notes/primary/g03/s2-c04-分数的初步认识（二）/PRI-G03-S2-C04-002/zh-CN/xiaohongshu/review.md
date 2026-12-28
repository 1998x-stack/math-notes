# Editorial revision: PRI-G03-S2-C04-002

Restrict denominator comparisons to positive denominators and a common positive numerator. Use equal-sized bars divided into quarters to explain 1/2 > 1/4; compare two non-unit fractions and practice equality including zero numerators. Do not apply either shortcut when neither component matches.

Edition: zh-CN/xiaohongshu

- Content SHA-256: 3e7cbc96eb7d0cb8d0505930d9f9fdfc07092af96130eacc3cf7590353832dfa
- HTML SHA-256: 42278c3ff240407b52c9b39c452c1a1c9d604e9fe1608fc5b2df62f7137b00f7
- PNG manifest SHA-256: da8741bbbf84d4a26ad5d82c71e9c7ecc583ebea437d5605d4862daecb24b212
- Prior review SHA-256: 95996d90ca566ecdbca943899266e3c520965b7ec50636255963c55d5e8ed0a2 (historical only; available in Git)
- Schema, bilingual structure, communication and deterministic browser export: PASS.
- Independent math agent on revised assets: NOT_RUN. Editorial findings above are not human approval.
- Human visual and cross-edition visual review: NOT_RUN.
- Publication remains reviewing; math and visual pending.

## Pi 双语修订记录 · PRI-G03-S2-C04-002 · xhs-zh-cn

- 改动　解决历史异议（第3页图示把1/2画成4等份取2份=2/4；第4页“三等份比五等份大”错误）：第3页公式改为 `[■■][□□]` 对应 1/2（整体4个单位分2等份，每份2个单位，涂1份）、`[■][□][□][□]` 对应 1/4（整体4个单位分4等份，每份1个单位，涂1份），两行整体等长，明确分为2等份与4等份；block 标题改为“一半与四分之一 / A half and a quarter”，lead 改为“同样大的整体，分成2份与4份，每份大小不同。”；第4页 block 改为“每份1/3比1/5大，各取2份。/ Each 1/3 is greater than 1/5; take 2 of each.”，纠正原“三等份比五等份大”；第9页 takeaway 吸收阅读稿“先找相同点；同分母比分子，同正分子比分母；都不同不能直接套。/ Equal denominator: compare numerators; equal positive numerator: compare denominators; not if both differ.”。吸收封面/第2页阅读稿并新增“图 1｜同样的整体分成5等份，取3份比取2份多。”block（归档 illustrations.json，sha256 91bed358…，清除 text_only_cover）。六版重新导出，布局、通信、parity、audit、PNG 清单与 ZIP 校验通过。
- 演算　第3页图示：上行 `[■■][□□]` 整体4个小方格，分成2等份、每份2格，涂1份为整体的2/4=1/2；下行 `[■][□][□][□]` 同一整体4格，分成4等份、每份1格，涂1份为1/4；同分子1且分母2<4，故1/2>1/4。第4页：每份1/3大于每份1/5，各取2份得2/3>2/5（通分10/15>6/15）。其余：3/5>2/5（同分母5，3>2）；3/8<5/8（同分母8，3<5）；0/3=0/5=0（分母正，分子0取0份，同正分子口诀不适用于0）。条件“分母为正、同正分子”在各卡保留。
- 独立复核　中英文六版结构、数值、公式与 MathML 一致；build(content.json)==note.html，无 reading-edition 残留；tools/verify_repair_topic.py PRI-G03-S2-C04-002 输出 `"ok": true`；DOM 布局、communication、parity、audit（无 text_only_cover）、PNG 清单与 ZIP 校验通过；illustrations.json 哈希与 figures/fig-01.png 一致；未改动 publication.json（保持 reviewing）；人工视觉审查 NOT_RUN，现有 PNG 来自 Skill export.py。
