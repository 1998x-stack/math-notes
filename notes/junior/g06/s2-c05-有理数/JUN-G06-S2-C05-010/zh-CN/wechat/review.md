# Editorial revision: JUN-G06-S2-C05-010

Positive integer exponents cover positive, negative and zero bases; 0 raised to a positive integer is 0, and exponent 1 returns the base. For a≠0 and positive integer m, aᵐ/aᵐ=1 motivates a⁰=1; 0⁰ is not defined in this lesson.

Edition: zh-CN/wechat

- Content SHA-256: aa9f5bbdbc54205e589db43b9ede207cad35b617906172ca4e9ac162d42f3dd4
- HTML SHA-256: 8bb1d787e681b9002f1b107d6f9225d274cb8d621eb1ecad169a0a7563950690
- PNG manifest SHA-256: 489d04ed1b5126557f8c587342910b90a3c6d7f80d752b40c4b9fd803aa6652a
- Prior review SHA-256: bde52c5537e05a5da21362c1faf6a6fd367a2d5710427d9e84aeb6482df59607 (historical only; available in Git)
- Schema, bilingual structure, communication and deterministic browser export: PASS.
- Independent math agent on revised assets: NOT_RUN. Editorial findings above are not human approval.
- Human visual and cross-edition visual review: NOT_RUN.
- Publication remains reviewing; math and visual pending.


## Pi 双语修订记录 · JUN-G06-S2-C05-010 · wechat-zh-cn

- 改动　第1页封面提示只说明括号内负号属于底数，未说明括号外负号如何处里，且与阅读稿中更完整的表述不一致；第4页零次幂理由从 aᵐ÷aᵐ=1 直接跳到规定 a⁰=1，缺少商法则延伸到相同指数相除这一关键环节。已用最少改动同步这两处，不改变公式、条件或练习。
- 演算　独立核验：(−2)⁴=(−2)(−2)(−2)(−2)=16，−2⁴=−(2·2·2·2)=−16；练习 (−3)³+(−3)²=−27+9=−18。零次幂：a≠0 时 aᵐ÷aᵐ=1，沿用幂的商法则将其记为 aᵐ⁻ᵐ=a⁰，故只能规定 a⁰=1；例如 2⁰=1。
- 另一次模型复核　逐项核算：(−2)⁴=16，−2⁴=−16；(−3)³=−27，(−3)²=9，所以 (−3)³+(−3)²=−18。练习卡只给题，答案卡在后并逐步算出符号和数值，练习没有在前页被原样解答。零次幂严格限定 a≠0；取 a=1、−1、2 时结果均为 1，而 a=0 已被排除，0⁰ 明确不定义。边界条件也一致：n 为正整数时 0ⁿ=0、a¹=a；正底数的幂为正，负底数偶次幂为正、奇次幂为负。中英文公式、MathML 结构、结论与适用条件相互一致，未发现原题条件被替换。阅读稿中额外出现的 (−2)⁴ 底数为 −2、2⁰=1 等例子只是补充说明；关键的零次幂理由已完整保留在卡片中，因此没有关键讲解遗失。
- Skill 构建、DOM 边界、PNG 清单及 ZIP 校验通过。人工视觉检查 NOT_RUN。保留 reviewing。


## Pi 双语修订记录 · JUN-G06-S2-C05-010 · wechat-zh-cn

- 改动　第3页例题仅用“偶次幂为正”断言结果，未说明负因数配对为何得正；已改为展示 (-2)^4 的配对相乘过程。第4页理由把商法则写成“可把 aᵐ÷aᵐ 记作 a⁰”，逻辑含混；已改为由指数相减得 a⁰、再由商为1说明规定 a⁰=1 的一致性。第6页反馈只写出 -27 和 9，未落实第5页“写出每一步”的要求；已补出逐次相乘步骤。仅修改双语区块文字，公式与 MathML 未动，中英文对应字段数字与运算符序列一致。
- 演算　独立计算：(-2)^4=(-2)×(-2)×(-2)×(-2)=4×4=16；-2^4=-(2×2×2×2)=-16，二者符号相反。零次幂核对：a≠0 时 aᵐ÷aᵐ=1，而按同底数幂相除指数相减得 m−m=0，即 a⁰，故规定 a⁰=1。练习核验：(-3)³=9×(-3)=-27，(-3)²=9，所以原式=-27+9=-18，与反馈一致。
- 另一次模型复核　逐页核算：概念页给出正整数指数 n 时 aⁿ 为 n 个 a 相乘，底数、指数和幂的术语正确；例中 (−2)⁴=(−2)(−2)(−2)(−2)=4×4=16，而 −2⁴=−(2⁴)=−16。零次幂页条件 a≠0，aᵐ÷aᵐ=1 且指数差 m−m=0；这是把同底数幂商法则延伸到零指数的动机，结论是规定 a⁰=1，并明确本课不定义 0⁰，没有把 0⁰ 当成 1。练习 (−3)³=(−3)×(−3)×(−3)=−27，(−3)²=9，故和为 −27+9=−18，反馈页答案与步骤一致；回顾页 0ⁿ=0 限于正整数 n，a¹=a，a⁰=1 限于 a≠0，正底数幂的符号及负底数奇偶性均在该范围内成立。中英文内容对应，MathML 中 (−2)⁴ 的括号属于底数、−2⁴ 的负号在幂运算之外，优先级正确；原题条件未被偷换。阅读稿正文为空，不存在遗漏的独有条件；gallery_alt 仅保留封面结论，其数学表述与正文一致，未据此确认图像。未发现需修复的实质问题。
- Skill 构建、DOM 边界、PNG 清单及 ZIP 校验通过。人工视觉检查 NOT_RUN。保留 reviewing。


## Snowball asset binding · aead282b1a6148f9b8c7ffd327d9bf42

The preceding asset hashes identify historical revision `76858ce8d88af3cf3db350181969117146f8d900`. The following digests identify this edition for the current review. Publication and human approval are unchanged.

- Content SHA-256: 5e1428ad27bce0d05ffbd02556ef4e8751b22ae1eda45b504dcda01e7da5e329
- HTML SHA-256: 3407fdc58c114af1d4a1e3d706380d5b0a91cf7cf8cdf7867de52d77701e24ef
- PNG manifest SHA-256: 251400a78378259483d7931d5e0dfa3bc2531719859863f20d98b59392a06631


## Snowball · JUN-G06-S2-C05-010 · aead282b1a6148f9b8c7ffd327d9bf42

Independent arithmetic and domain check: (−2)⁴ = [(−2)(−2)]² = 4² = 16, while −2⁴ = −(2·2·2·2) = −16. (−3)³ = (−3)(−3)(−3) = 9·(−3) = −27, (−3)² = (−3)(−3) = 9, so (−3)³+(−3)² = −27+9 = −18. For a ≠ 0 and positive integer m, aᵐ÷aᵐ = 1 and the extended quotient rule gives aᵐ−ᵐ = a⁰; this motivates the definition a⁰ = 1, while 0⁰ is explicitly left undefined. For positive integer n: 0ⁿ = 0, a¹ = a (including a = 0), and a⁰ = 1 only when a ≠ 0. A positive base has positive integer power; a negative base has positive even power and negative odd power. Boundary checks: n = 1 returns the base, a = 0 is excluded only from the zero exponent, and n = 0 is outside the positive-integer product definition. These agree with the source row formulas (−a)²=a² and (−a)³=−a³. No equality-case or extraneous-solution issue arises; no units or geometric construction are involved. Practice has no leaked answer, and the following card supplies the linked worked feedback.

Replace only en.1.cue 'Check brackets first' with 'Key rule' and zh-CN.1.cue '先看括号' with '关键规则' via changes keys en.1.cue and zh-CN.1.cue across all six editions; keep title, eyebrow, lead, takeaway text, layout, card count, platform footers and all other cards unchanged.
Replace only en.3.cue 'Check exponent' with 'Remember' and zh-CN.3.cue '看指数' with '记住' via changes keys en.3.cue and zh-CN.3.cue across all six editions; keep title, formula (−2)⁴=16, −2⁴=−16, block headings and text, takeaway text, layout, card count, platform footers and all other cards unchanged.
Replace only en.4.cue 'Check condition' with 'Remember' and zh-CN.4.cue '先看条件' with '记住' via changes keys en.4.cue and zh-CN.4.cue across all six editions; keep title, formula a⁰=1 with a≠0, block headings and text, takeaway text, layout, card count, platform footers and all other cards unchanged.
Preserve the historical review and append verified current hashes with the prior commit.

The 55 attached images were covered by the supplied per-image records: full-resolution cards, six 01–06 preview sheets, six 07 preview sheets, and the gallery figure. Page-specific card observations: 01 cover shows eyebrow, title, comparison subtitle and bottom key-rule panel with exact platform/account footer; 02 shows the boxed aⁿ product, Base/Exponent sections and Meaning takeaway; 03 shows the comparison formula, Inside/Outside brackets and Remember; 04 shows a⁰=1, a≠0, Condition/Reason/Remember; 05 shows the practice formula, Think first/Requirement and dashed Try independently block; 06 shows the feedback formula, Odd/Even power and Check answer; 07 shows the three case rows, Exponent 1 and Think callout. Across English and Chinese and all three platforms, records report dark navy/gray text on pale backgrounds with strong contrast, legible superscripts, minus signs, parentheses, ×, ≠ and ellipses, and no clipping, collisions, overlaps, missing glyphs or cut-off card text. Exact footer strings and counters are visible on each card; cover English title wraps to two lines while Chinese fits one, without defect. HTML/CSS geometry places headers at the top and core title blocks in the upper body, so the documented central-square crop retains core titles; cover title blocks start well above y=1260, while bottom takeaways/footers may fall outside that crop by design. The cover has a large intentional optical gap (manifest maxGap 413 en / 589 zh), recorded as a warning, not a collision or crop. Preview sheets are orientation aids; the 01–06 sheets omit card 07 and the separate 07 sheets show it. One thumbnail-scale zh-CN/wechat sheet record appeared to read '0⁰=0', but the full-resolution card-07, content.json, HTML and other records read '0ⁿ=0', so this is a downscaled-glyph misread refuted by candidate evidence. Gallery-only fig-01 shows two pale formula bars reading (−2)^4 = 16 and −(2^4) = −16, centered, high-contrast and uncropped.

Human visual review NOT_RUN. Publication unchanged.
