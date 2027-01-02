# Editorial revision: PRI-G01-S2-C04-002

Original card 03 lacks the actual conversion chain and has excessive whitespace. Add localized MathML chain with units; avoid implying conversion must proceed in two separate calculations.

Edition: zh-CN/douyin

- Content SHA-256: ccf03428dd581b712ba6d62cec437d66157345173fe42936f7c59576863be19f
- HTML SHA-256: 24ccd1ebbfc8b53bcbcd3089944d2bfe9673b0115783c2de0d01556484e12dc7
- PNG manifest SHA-256: 83bd40d8592364ca7bcbda9899d259318e8c7285f1eb59963c5f881fcf51beae
- Prior review SHA-256: 795d6ab5cff98158c8f77ed1d396eb07ce04641ea96ab8543ae7ac965ff6c12b (historical only; available in Git)
- Schema, bilingual structure, communication and deterministic browser export: PASS.
- Independent math agent on revised assets: NOT_RUN. Editorial findings above are not human approval.
- Human visual and cross-edition visual review: NOT_RUN.
- Publication remains reviewing; math and visual pending.


## Pi 双语修订记录 · PRI-G01-S2-C04-002 · douyin-zh-cn

- 改动　第3页中英文lead原为“先看两次换算的关系。”/“Connect the two unit conversions.”，只是空泛提示，没有说明从元到分为何是100分。改为沿用相邻单位两次换算的具体表述，与页面公式一致，不涉及公式或结构改动。
- 演算　1元=10角，1角=10分，所以1元=10×10=100分。5元=5×10=50角；70角=70÷10=7元。练习：60分÷10=6角，验算6×10=60分。
- 另一次模型复核　逐页核算：1元=10角、1角=10分，故10角=100分、1元=100分；5元=5×10=50角，70角=70÷10=7元，60分=60÷10=6角，且6角=6×10=60分，反向验算成立。中英文标题、讲解、公式、练习与答案的单位和数量一致；MathML 的等式、乘除号及次数均正确。练习页未提前给出60分=6角的答案，仅提供“每10分一组”的方法提示；题目条件与原稿一致，答案页也保留了反向验算的关键推理。对照讲解稿，元到分须经角、每组10分等解释均已体现在卡片或练习提示中；gallery_alt 的说明“从元到角、再到分每一步都是10倍”与正文数学一致。
- Skill 构建、DOM 边界、PNG 清单及 ZIP 校验通过。人工视觉检查 NOT_RUN。保留 reviewing。


## Pi 双语修订记录 · PRI-G01-S2-C04-002 · douyin-zh-cn

- 改动　英文第1页标题“Money conversions”易被理解为货币兑换而非人民币单位换算；导语“How do yuan, jiao and fen convert?”缺少施动者且搭配不自然。改为“Converting money units”和“How do we convert between yuan, jiao and fen?”，数学条件与数字序列未变，其余页面无缺陷。
- 演算　1元=10角，10角=10×10分=100分；5元=5×10=50角；70角=70÷10=7元。练习：60分=60÷10=6角，换回检查6×10=60分，成立。
- 另一次模型复核　逐页核算：1元=10角、1角=10分，故1元=100分；5元=5×10=50角；70角=70÷10=7元；练习60分=60÷10=6角，回算6角=6×10=60分，均正确。中英文条件、结论和单位一致；MathML中的等式、乘除运算及数字均与正文相符；练习未在前页原样解答，且保留了“每10分一组”的关键推理，答案页可核对。修订稿与原稿对照，仅英文封面标题和引导语有措辞调整，未丢失原题条件或讲解；gallery_alt中英文均只表述“元→角→分每一步数量乘10”，数学上成立，未据此推断图形或像素。
- Skill 构建、DOM 边界、PNG 清单及 ZIP 校验通过。人工视觉检查 NOT_RUN。保留 reviewing。


## Snowball asset binding · 89889d5ea8ca42278f18a0f9ed54d770

The preceding asset hashes identify historical revision `9c8a2ae42f6482fc553a1f49fec86761c3ec1360`. The following digests identify this edition for the current review. Publication and human approval are unchanged.

- Content SHA-256: f305bb40d513f77304841fcf066ab5c0b79786d54919196217e994020f8f0086
- HTML SHA-256: 74fa2947a2bf4aabc80aab25cb4cd131d94573c231a4db580e473a822c0ec2e1
- PNG manifest SHA-256: 7fec896a9562ea50f36fa89e347c0dd4620926170f794cf4f7327431b0da591b


## Snowball asset binding · 94295838e7a94407afeaff9a502714f9

The preceding asset hashes identify historical revision `c94d0875908a815105fb842ad085de00a67249bc`. The following digests identify this edition for the current review. Publication and human approval are unchanged.

- Content SHA-256: d7e53d78fe0949ebc4834009a4996d7026f2ce535e5631016e53fd391c77f99a
- HTML SHA-256: 1df8af5e57d5a84955a459c0fc76fadb2a47dcd4b9542330eab0616a0c8dd427
- PNG manifest SHA-256: d8b43ddf48a5ba883d2f68884eec630b554b763af05adc12bc31b7dcb19f3eca


## Snowball · PRI-G01-S2-C04-002 · 94295838e7a94407afeaff9a502714f9

Independent derivation: 1 yuan = 10 jiao and 1 jiao = 10 fen, so 1 yuan = 10×10 = 100 fen; reverse check 100÷10 = 10 jiao and 10÷10 = 1 yuan. 5 yuan = 5×10 = 50 jiao (5 groups of 10 jiao); 70 jiao = 70÷10 = 7 yuan (7 groups of 10 jiao, 7×10 = 70); 60 fen = 60÷10 = 6 jiao (6 groups of 10 fen), inverse 6×10 = 60. All examples are exact, unique, nonnegative primary-level integer amounts; no rounding, remainder, lost solution, extraneous solution, or boundary case. MathML/content tokens match exactly: 1 yuan=10 jiao and 1 jiao=10 fen; 1 yuan=10 jiao and 10 jiao=100 fen; 5 yuan=50 jiao; 70 jiao=7 yuan; 60 fen=6 jiao. Card 3's rejection of '10 fen' is correct, and figure 1→10→100 with two ×10 arrows matches. Card 6 has practice q1 with only the method hint 'groups of 10'; card 7 has answer_to q1 and gives 60 fen=6 jiao plus reverse check, so there is no answer leakage. The source row's formulas and examples 5元→50角 and 70角→7元 are preserved; 60分→6角 is a coherent added practice.

Replace cards 4, 5 and 7 formulas with unit-bearing conversion equalities (5元=50角 / 5 yuan = 50 jiao; 70角=7元 / 70 jiao = 7 yuan; 60分=6角 / 60 fen = 6 jiao) and replace multiplication/division takeaways with Grade One grouping wording that preserves the same conversions and the 10-unit groups.
Preserve the historical review and append verified current hashes with the prior commit.

All 55 supplied image records were inspected at full and phone scales. en/douyin cards 01–07: 01 Converting money units/subtitle/Goal; 02 Adjacent units with two boxed equations and Notice; 03 Yuan and fen with chain and 'not 10 fen'; 04 Example: 5 yuan; 05 Example: 70 jiao; 06 Your turn with dashed separator and grouping hint; 07 Answer and check. Every footer reads 'Douyin 上海初高中数学直通车 @emptyandbetter' with counters 01/07–07/07; dark-green text on cream/pale green is high-contrast with no collisions or clipping; en-douyin-0 and en-douyin-6 are orientation sheets. en/wechat has the same page content/layout, every footer 'WeChat 上海初高中数学直通车 ID: emptyandbetter' with 01/07–07/07, no clipping/overlap; en-wechat-0 and -6 are orientation sheets. en/xiaohongshu has the same seven pages; every HTML/CSS footer is 'Xiaohongshu 初高中数学 ID: 575281238' with 01/07–07/07; one record's card-03 footer wording '初中数学' is refuted by the exact HTML footer '初高中数学' injected on every card; en-xiaohongshu-0 and -6 are orientation sheets. zh-CN/douyin cards 01–07: 进率与换算/学习目标, 相邻单位进率/观察, 元和分/观察, 例：5元换角/跟着做, 例：70角换元/跟着做, 独立试做/先自己做, 答案与检查/核对; footers '抖音 上海初高中数学直通车 @emptyandbetter' with 01/07–07/07; Chinese glyphs are crisp, card 03 has a natural line break, no collisions or crops; zh-CN-douyin-0 and -6 are orientation sheets. zh-CN/wechat has the same seven pages with footers '微信 上海初高中数学直通车 ID: emptyandbetter' and counters 01/07–07/07, strong contrast, no clipping; zh-CN-wechat-0 and -6 are orientation sheets. zh-CN/xiaohongshu has the same seven pages with footers '小红书 初高中数学 ID: 575281238' and 01/07–07/07; one card-01 record's '怎样换算？' is refuted by HTML/content '怎样换？'; zh-CN-xiaohongshu-0 and -6 are orientation sheets. Gallery fig-01 shows a fully visible 1→10→100 horizontal flow with ×10 above both arrows, dark-green labels on cream/green, no footer; it is not referenced by any card or HTML. Center-square CSS geometry gives internal h1 top ≈64+42+16+2+56 = 180 px and cover h1 below the eyebrow at ≈254 px, so core titles remain within y=180..1260; header/footer/bottom-takeaway cropping is expressly allowed and no card clipping is reported.

Human visual review NOT_RUN. Publication unchanged.
