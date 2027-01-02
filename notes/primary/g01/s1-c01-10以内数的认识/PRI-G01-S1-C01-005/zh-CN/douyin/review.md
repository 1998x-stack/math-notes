# Editorial revision: PRI-G01-S1-C01-005

Original 5 partition table correctly lists four ordered positive pairs. Explicitly show each pair sums to 5; distinguish the exercise restriction from allowing zero in general.

Edition: zh-CN/douyin

- Content SHA-256: 480ebe95c6c880f6d9b02666b17839c0a3e268332121d2e79b520cee7bbe8ba4
- HTML SHA-256: 2574b0d009e721cea7940be9e94508cf232c94147f58239b48b8fb083b8c892f
- PNG manifest SHA-256: 541845d21fa90db61c770ca22e14d84e9ff51c2aa97ca7c3d3fbdbfaf79cfb0c
- Prior review SHA-256: 9a03080ec9535d0b862de403208cd5ee754abc6cba08f98120466c973eef525b (historical only; available in Git)
- Schema, bilingual structure, communication and deterministic browser export: PASS.
- Independent math agent on revised assets: NOT_RUN. Editorial findings above are not human approval.
- Human visual and cross-edition visual review: NOT_RUN.
- Publication remains reviewing; math and visual pending.


## Pi 双语修订记录 · PRI-G01-S1-C01-005 · douyin-zh-cn

- 改动　第5页练习的takeaway原写“数未知部分的小棒”，但同页图注明确问号表示未知部分，未知小棒并未显示，无法通过数它求解；英文“Count the sticks in the unknown part.”同样不可执行。改为提示用已知部分与未知部分合成整体的分与合思路，不直接给出答案4，并保持中英文数字顺序一致。
- 演算　5的分解为1+4=2+3=3+2=4+1=5；例题给出6=2+4，合起来检验2+4=6成立；练习7分成3和几，由3+4=7得未知部分是4，在正整数范围内唯一；第6页核对7=3+4无误。
- 另一次模型复核　核算：5=2+3；有序分解1+4、2+3、3+2、4+1均满足两部分至少为1且和为5，相邻行左增1、右减1，无重复遗漏；例题2+4=6；练习7=3+4，故未知部分是4，答案3和4正确。中英文题意、数词、单位（根/sticks）及结论一致；MathML各行均为合法的1至4加对应数等于5，内容与正文一致。编号number-bond-5、number-bond-6、number-bond-7-question、number-bond-7与各页整体、部分及未知项关系相符；gallery_alt只核到“5分支为2和3”的数学说明，不据此确认像素或几何。练习q1的答案位于其后答案页，前页只有5的分解和6分成2与4，没有提前原样给出7分成3和4；把原稿“数未知部分的小棒”换成“想3和几合起来是7”，关键推理仍可读，且与问号表示未知部分不冲突。阅读稿答案页补充的整体与部分关系在卡片中由“合起来是7，不增不减”体现，无关键条件遗失。
- Skill 构建、DOM 边界、PNG 清单及 ZIP 校验通过。人工视觉检查 NOT_RUN。保留 reviewing。


## Snowball asset binding · 2320cf4a91c24fe68231768738341527

The preceding asset hashes identify historical revision `3e070543b19a6ef1db5a88350dbeda42b664c9cd`. The following digests identify this edition for the current review. Publication and human approval are unchanged.

- Content SHA-256: a5234f690b92b39c34cb9c5780f25f37d0cef7b68ee6d2cc0b66d6afe207bd3e
- HTML SHA-256: 715a1a14e7187207852b6c2f6fced4e4eee50e14baf7f87b31f87678a3fac04b
- PNG manifest SHA-256: a8da6f9df1ec20ab44ec450f1950cceb171943b83ddeb7b8d5bdf132cce9ee7e


## Snowball asset binding · 134195b47e00470aa2ebd1f906967a59

The preceding asset hashes identify historical revision `91d538a9c26f70f8558939dde41850a5e1de08bf`. The following digests identify this edition for the current review. Publication and human approval are unchanged.

- Content SHA-256: a5234f690b92b39c34cb9c5780f25f37d0cef7b68ee6d2cc0b66d6afe207bd3e
- HTML SHA-256: ac83edd19818ab2b4b7519d34328f96c4be8a56bae3f3f17505ce52ccdb0571f
- PNG manifest SHA-256: f52eb147df3a701a8705c007d87f044f90ccd8026b41fc21f3b002b1ba3efaac


## Snowball asset binding · 48d291f09ad54be9b8176337f1552149

The preceding asset hashes identify historical revision `1ca8e5b5ad869dbf2b121399b7ead1b72efed263`. The following digests identify this edition for the current review. Publication and human approval are unchanged.

- Content SHA-256: a5234f690b92b39c34cb9c5780f25f37d0cef7b68ee6d2cc0b66d6afe207bd3e
- HTML SHA-256: e5a8291ee549144ab9a53d6f77459a944a1a1da104af3c85185223f6a4182287
- PNG manifest SHA-256: f52eb147df3a701a8705c007d87f044f90ccd8026b41fc21f3b002b1ba3efaac


## Snowball asset binding · 6b7a591dd6a143a18438b0fbdfa95424

The preceding asset hashes identify historical revision `b36d0fcdce07b79d2fc1ee435cc7e9b22c691b7c`. The following digests identify this edition for the current review. Publication and human approval are unchanged.

- Content SHA-256: 7323a14822e0b70b0484c4c97760fc29d1616dd7944fe6921983c4301e939f6a
- HTML SHA-256: 407ca94b45be35e62077a0a1eb33d550c5e1f9898058207cb0ef55c6edab41d8
- PNG manifest SHA-256: b9463b4ed32651626913a170c2c00266ea8f6535fce0100b71cb8aaac87c8ab5


## Snowball · PRI-G01-S1-C01-005 · 6b7a591dd6a143a18438b0fbdfa95424

Independent derivation: for whole W and parts A,B, W=A+B. With the explicit positive-part restriction A,B>=1 and W=5, the ordered solutions are exactly (1,4),(2,3),(3,2),(4,1); adjacent steps change (A,B) by (+1,-1), preserving A+B=5. The boundary pairs involving 0 ((0,5),(5,0)) are correctly excluded by the stated task condition. For W=6, 2+4=6. For the practice card, 7=3+x gives unique x=4, and the next card checks 3+4=7. Exact diagram counts are 5=2+3, 6=2+4, 7=3+? with four countable sticks, and 7=3+4. Alternative checks: all six editions use the same six-card sequence, same figures, same MathML for 1+4=5, 2+3=5, 3+2=5, 4+1=5, adjacent practice/answer linkage q1/answer_to, and matching English/Chinese numerals and operators. The zh-CN/xiaohongshu card 5 SVG has data-label="?" for the right part and prints 7, 3, and ? but not the numeric answer 4; the four drawn sticks are the documented input to counting for this question preset, so the batch-39 answer-leak claim is refuted by the SVG and explicit figure contract.

Replace only en.1.cue 'Goal' with 'Key rule' and zh-CN.1.cue '学习目标' with '关键规则' via changes keys en.1.cue and zh-CN.1.cue across all six editions; keep title, lead, takeaway text, layout, card count, practice/answer linkage q1, platform footers and all other cards unchanged.
Preserve the historical review and append verified current hashes with the prior commit.

Full-resolution card records for all six editions show cream paper with dark-green text, clear headers, and consistent labels. EN cards 1-6: 'Parts and whole' with Key rule; Whole 5 -> Part 2 + Part 3; four equations 1+4, 2+3, 3+2, 4+1; Whole 6 -> Part 2 + Part 4; Whole 7 -> Part 3 + dashed Part ?; Whole 7 -> Part 3 + Part 4. ZH cards 1-6 mirror these with 分与合, 整体 5/6/7, 部分 2/3/4/?. All reported glyphs, diagram labels, equations, counters and platform footers are legible, high-contrast, unclipped and non-overlapping. In zh-CN/xiaohongshu card 5, the dashed 部分？ box visibly contains four bars; this matches the documented question figure and is not mislabeled as 4. Preview sheets corroborate layout and counters but were treated only as orientation aids. Gallery-only fig-01 shows five top bars branching to two green left bars labeled 2 and three rust-brown right bars labeled 3, fully visible and legible; it is not referenced by any card HTML and is optional enrichment.

Human visual review NOT_RUN. Publication unchanged.
