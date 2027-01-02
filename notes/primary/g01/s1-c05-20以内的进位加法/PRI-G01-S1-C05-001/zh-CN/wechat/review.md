# Editorial revision: PRI-G01-S1-C05-001

Original card 02 count verified: nine circles, six squares. First two rows contain ten counters; remaining row contains five. Explicitly explain the row boundary for each example.

Edition: zh-CN/wechat

- Content SHA-256: 58fccddee1b0c34092332a0cdb6526fa7afe71cf13fd6be5efc3a1280c1d0f72
- HTML SHA-256: db96ca19367ef5347f870bae681e41d2c3219d834dd615505ceca2eeac36f7fe
- PNG manifest SHA-256: dd0da411843a9b02d7faedd2a7e4791ef7dd8cbbe7afaeab14ecde69e1e064ce
- Prior review SHA-256: e63365a539b009e850633fdf002046b6568882fabb5aaa661abe38ba4eca2714 (historical only; available in Git)
- Schema, bilingual structure, communication and deterministic browser export: PASS.
- Independent math agent on revised assets: NOT_RUN. Editorial findings above are not human approval.
- Human visual and cross-edition visual review: NOT_RUN.
- Publication remains reviewing; math and visual pending.


## Pi 双语修订记录 · PRI-G01-S1-C05-001 · wechat-zh-cn

- 改动　第1页 takeaway 只写到凑成10，漏掉“再加剩余”，方法不完整，中英文同步补全；第4页英文 takeaway 用 how much 询问可数量不自然，改为 how many more ... make 10，且不泄露答案；第1页英文 eyebrow 的 Carrying addition 搭配生硬，改为 Addition with carrying。其余例题、答案、练习与图示数值核对无误。
- 演算　独立计算：9+6=9+1+5=10+5=15；8+5=8+2+3=10+3=13；练习7+6=7+3+3=10+3=13，与答案页一致。图示核验：9个圆点加6个方块共15个，8个圆点加5个方块共13个，7个圆点加6个方块共13个，均与对应拆分一致。
- 另一次模型复核　逐卡核算：9+6中把6分成1和5，9+1+5=10+5=15；对应MathML计数为9个●、6个■，即先补1个成10，再余5个。8+5中把5分成2和3，8+2+3=10+3=13；计数为8个●、5个■，即先补2个再余3个。练习卡只提出7+6并提示“先想7差多少到10”，前页没有原样解答；答案卡把6分成3和3，7+3+3=10+3=13，计数为7个●、6个■，即先补3个再余3个，公式、文字与图示计数一致。中英文的条件、公式、拆分数和结论一致，英文措辞差异不改变题意；阅读稿中的“看差几、拆加数、凑成十、加剩余”与卡片已有推理一致，没有丢失关键步骤。封面gallery_alt的数学说明为9个点加1个方块凑成10、余5个方块，符合9+1+5；这里只核对说明中的数学，不据此确认像素或几何。
- Skill 构建、DOM 边界、PNG 清单及 ZIP 校验通过。人工视觉检查 NOT_RUN。保留 reviewing。


## Snowball asset binding · 14f46a1da02b410aa198513e89d67a45

The preceding asset hashes identify historical revision `b6d66b5987828a1fa994a286392d908128f92def`. The following digests identify this edition for the current review. Publication and human approval are unchanged.

- Content SHA-256: 4a75a3d63d2c931094067dc8477dce4ef906221b0bc6560023d5c548929eb890
- HTML SHA-256: 51f7b7d4d10d28e6871e9efa36f32bd26e8d7e0828af63f9e9a7a25ec09d5f72
- PNG manifest SHA-256: 740e4108a3200d824c7bce3e83994fc301520c8058db208df8587298e69145ac


## Snowball asset binding · cf6a4e5b22104a35b33d929b9b5e7544

The preceding asset hashes identify historical revision `35050c0cdd410e0719dafc5d0e13422bdd717272`. The following digests identify this edition for the current review. Publication and human approval are unchanged.

- Content SHA-256: 03f6331de18020e60ca22153567a5f886c7cf693001846278a70950e363f6b9e
- HTML SHA-256: e4d7c0fd019ae28750a785365a4626674451cc61d2251035f57c2b4a6e4c5c67
- PNG manifest SHA-256: 6c44ea725b07ea78a22ad3812d66b154305d9fcf7f1286937e9176eee3c6df47


## Snowball · PRI-G01-S1-C05-001 · cf6a4e5b22104a35b33d929b9b5e7544

Direct recomputation from content.json/note.html/MathML: 9+6 has complement 10-9=1, so 6=1+5 and 9+1+5=10+5=15; 8+5 has complement 10-8=2, so 5=2+3 and 8+2+3=10+3=13; 7+6 has complement 10-7=3, so 6=3+3 and 7+3+3=10+3=13. Alternative checks: 15-10=5, 13-10=3, 13-10=3, and direct sums 9+6=15, 8+5=13, 7+6=13. All are carrying cases within 20; no variables, equations to solve, extraneous/lost roots, degeneracies, or units are involved. Exact diagram counts from the MathML arrays: card 2 has 5+4=9 circles and 1+5=6 squares, first two rows 10, remainder 5; card 3 has 5+3=8 circles and 2+3=5 squares, first two rows 10, remainder 3; card 5 has 5+2=7 circles and 3+3=6 squares, first two rows 10, remainder 3. Geometry/CSS check: cards are 1080x1440; core titles sit well inside the simulated center-square y=180..1260 range (cover h1 roughly y≈254–386; inner h1 roughly y≈232–323, lower only if the English header wraps), with no card clipping. CSS token contrast is approximately 9.8:1 ink/paper, 5.7:1 muted/paper, and 5.3:1 accent/paper. Practice card 4 gives question_id q7plus6 without printing 13, 10+3, or 3+3; card 5 immediately follows with answer_to q7plus6 and the correct answer 13.

Replace only en.5.cue 'Check' with 'Remember' and zh-CN.5.cue '再检查' with '记住' via changes keys en.5.cue and zh-CN.5.cue across all six editions; keep the worked answer, formula, decomposition, counter diagram, takeaway text, answer_to linkage, layout, card count, platform footers and all other cards unchanged.
Preserve the historical review and append verified current hashes with the prior commit.

Based only on the supplied 37 per-image split-pass records (not direct pixel inspection): all 30 standalone cards across en/zh-CN and Douyin/WeChat/Xiaohongshu are reported sharp and high-contrast dark green on cream, with intact headers, card titles, formulas, labels, rules, footers, and page counters, and with no overlaps, clipping, or crops. Card-specific observations: covers show 9+6→10+5=15; explanation cards show the stated 9-circle/6-square diagram arranged 5 circles, 4 circles+1 square, 5 squares; example cards show 8 circles/5 squares arranged 5 circles, 3 circles+2 squares, 3 squares; practice cards show 7+6 with intentional blank workspace and no answer; feedback cards show 7+6=13 with 7 circles/6 squares arranged 5 circles, 2 circles+3 squares, 3 squares. English and Chinese cards report the same counts and legible equations; Chinese cards 2–3 wrap '个。' onto a short second line but it remains fully visible. The six preview sheets are orientation/reduced-scale aids only; their downscaled glyphs and sheet edges are not treated as card defects, and the en-xiaohongshu sheet's downscaled '10 circles' misread of card 2 is refuted by the standalone card record and HTML '9 circles'. The gallery-only fig-01.png shows a 2x5 ten-frame with 9 circles+1 brown square, a plus sign, a five-cell strip of brown squares, and equation 10+5=15; it is optional archive enrichment absent from all cards, with no visible defect recorded. Central-square simulation: core titles remain within y=180..1260; headers/footers/bottom takeaways lie near the card edges and may be cropped only by that simulation, not by the actual cards.

Human visual review NOT_RUN. Publication unchanged.
