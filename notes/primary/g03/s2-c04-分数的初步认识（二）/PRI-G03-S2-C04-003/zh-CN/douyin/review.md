# Editorial revision: PRI-G03-S2-C04-003

Use equal parts of the same whole in the model. Show 5/7 as the result, not a picture of the addition operation. Explain 1 = n/n for positive denominators, and distinguish the addition/subtraction step from optional equivalent-fraction simplification.

Edition: zh-CN/douyin

- Content SHA-256: 8cdf60fa8017a185812ea3827be27186e286a4486b19f83d127cfdd4176772a9
- HTML SHA-256: 8e353ef6c60bd5c55d08f80595e9e466989666d160e3a12d91c73cc910031439
- PNG manifest SHA-256: 946a7288effb09b3badf819b7faa10a2472d4d2447a64e56ad3b41e848646668
- Prior review SHA-256: f4c9ade8304085ab9c2594bbd83f94ee73d4004883358f0b46593e45c95c2397 (historical only; available in Git)
- Schema, bilingual structure, communication and deterministic browser export: PASS.
- Independent math agent on revised assets: NOT_RUN. Editorial findings above are not human approval.
- Human visual and cross-edition visual review: NOT_RUN.
- Publication remains reviewing; math and visual pending.


## Pi 双语修订记录 · PRI-G03-S2-C04-003 · douyin-zh-cn

- 改动　第1页封面导语“再学习把1写成分数”衔接含混，没有点明同分母运算中每份大小不变这一关键，改为先说明份数相加减、再引出把1写成分数；第3页图示页源稿导语只写“涂色部分是5/7”，把深绿、棕红两组说成单一涂色区域，未说明每份大小不变，改为说明两部分合占7份中的5份并保留5/7，和图中两组色块一致。其余例题、反馈与练习经核验无须改动。
- 演算　同分母计算只合并分数单位个数：2/7+3/7=(2+3)/7=5/7，不能把分母相加成14；1/3+2/3=3/3=1；练习1−2/5先写1=5/5，再得5/5−2/5=3/5，代回检验5/5=3/5+2/5成立；1/6+1/6=2/6=1/3，分子分母同除以2后值不变；1=3/3=5/5（分母非零）。图中深绿2份与棕红3份合为7份中的5份，与5/7一致。
- 另一次模型复核　逐页复核：第2页 2/7+3/7=(2+3)/7=5/7；第4页 1/3+2/3=3/3=1；第5—6页练习 1−2/5=5/5−2/5=3/5，练习前页未给出该题原解，答案页推理完整；第7页 1/6+1/6=2/6=1/3，约分用分子分母同除以2；第8页 1=3/3=5/5，并注明分母为正、分数分子分母相同才等于1。中英文公式、MathML分子分母、结论与术语一致。图形参数为5/7，与第3页“共占5份”的数学说明一致；未据gallery_alt确认几何或像素，其“2份深绿+3份棕红+2份未涂色=7份，其中5份涂色”的数学关系与5/7一致。阅读稿中的“同一整体平均分7份”“分母为正”“算后再约分”等条件均已在卡片正文或小结中保留，未发现关键条件遗失、原题条件偷换或需要修复的实质缺陷。
- Skill 构建、DOM 边界、PNG 清单及 ZIP 校验通过。人工视觉检查 NOT_RUN。保留 reviewing。


## Pi 双语修订记录 · PRI-G03-S2-C04-003 · douyin-zh-cn

- 改动　第3页图形仅由 numerator=5、denominator=7 定义，不能据此保证正文所称“深绿和棕红”两部分同时出现；正文却把只看份数的结论说成读图所见，属于图文不符。将中文和英文图示说明改为中性的“7等份中涂色5份，表示5/7”，并把标题从空泛的“看结果图”改为直说对象“5/7 的图示”。中英文数字与运算符序列一致，且不依赖画廊原版图也能独立读懂。
- 演算　独立核验：2/7+3/7=(2+3)/7=5/7；1/3+2/3=3/3=1；1−2/5=5/5−2/5=(5−2)/5=3/5；1/6+1/6=2/6=(2÷2)/(6÷2)=1/3。练习题答案仍为3/5，未改动任何公式或数值。
- 另一次模型复核　逐卡核算：2/7+3/7=(2+3)/7=5/7；1/3+2/3=3/3=1；1−2/5=5/5−2/5=(5−2)/5=3/5；1/6+1/6=2/6=(2÷2)/(6÷2)=1/3；小结中1=3/3=5/5均成立。规则均明确同分母、分母为正，未偷换适用条件；中英文公式、步骤和结论一致，MathML 分子分母及运算符完整。图示参数为分子5、分母7，与“7等份中取5份”的数学说明一致；gallery_alt 中2份、3份、2份合计2+3+2=7，涂色合计2+3=5，数学计数一致（不据此确认像素或几何形状）。练习1−2/5在前卡仅列题及提示5/5，未原样解答，下一张对比卡才给出答案并明确对应q1；修改后的视觉卡仍保留“7等份取5份”的关键说明，原稿颜色对应的信息不影响核心数学推理，无关键条件遗失。
- Skill 构建、DOM 边界、PNG 清单及 ZIP 校验通过。人工视觉检查 NOT_RUN。保留 reviewing。

## Pi 复核确认 · PRI-G03-S2-C04-003 · douyin-zh-cn

- 现状核对　队列仍标 blocked（英文第6页 block child overflow: P），但当前 HEAD（b2bdc6383c）已调整第6页文案，实测六版布局、通信、parity、PNG 清单与 ZIP 校验全部通过（英文第6页无溢出），build(content.json)==note.html，无 reading-edition 残留；tools/verify_repair_topic.py --allow-noop 输出 `"ok": true`，属陈旧 blocked 标签，无需改内容。
- 演算　同分母分数加减：分母相同且为正时，等份大小不变，只把分子相加减。2/7+3/7=(2+3)/7=5/7；第3页图示7等份涂5份表示5/7正确。例1/3+2/3=(1+2)/3=3/3=1（取完全部3份）。练习1−2/5：把1写成同分母分数5/5，5/5−2/5=(5−2)/5=3/5（不能把分母相减）。第7页1/6+1/6=2/6，分子分母同除以2约分为1/3，值不变。总结：分母相同且为正，1=k/k（如3/3、5/5），分子分母相同且分母为正时分数等于1；规则与第1—8页一致，练习未在第5页前给出答案。
- 独立复核　中英文六版结构、数值、公式与 MathML 一致；无阅读稿漂移；illustrations.json 哈希与 figures/fig-01.png 一致；不修改 publication.json（保持 reviewing）；人工视觉审查 NOT_RUN，现有 PNG 来自 Skill export.py。


## Snowball asset binding · 6a1a61c71c004a08b56ecfa312ac54aa

The preceding asset hashes identify historical revision `27195674b5726280d313be5241bdd0f6a844dd7b`. The following digests identify this edition for the current review. Publication and human approval are unchanged.

- Content SHA-256: bf79d5b94d384490a8164cc53724f92c0c40eb17a2207c40abb7b74d76508be8
- HTML SHA-256: 8e66b443081589e8d952c4fcab511815606d2cdde4b27e1a1185e4b4ef5d2202
- PNG manifest SHA-256: 523a93f4053d165635180faf7f4426589083aa287a5c3a5fcb1e05eb39dc9738


## Snowball · PRI-G03-S2-C04-003 · 6a1a61c71c004a08b56ecfa312ac54aa

For equal wholes and a positive denominator n, a/n and b/n share the unit 1/n, so a/n ± b/n = (a±b)/n. Exact checks: 2/7+3/7=(2+3)/7=5/7, equivalently 5/7−3/7=2/7 and 5/7=0.714285...=0.285714...+0.428571...; 1/3+2/3=3/3=1, with complement 1−1/3=2/3; 1−2/5=5/5−2/5=(5−2)/5=3/5, with inverse check 3/5+2/5=1; 1/6+1/6=2/6=(2÷2)/(6÷2)=1/3, and 1/3=2/6 because 1×2=2 and 3×2=6; 1=3/3=5/5 for positive denominators, with n/n=1 for every n>0 and n=0 excluded. The only practice item is unique: 1−2/5=3/5. A counterexample confirms the same-denominator restriction is essential: 1/2+1/3=5/6, not 2/5; subtracting denominators in 5/5−2/5 would produce denominator 0, so the warning is valid without displaying an undefined fraction. The fraction-circle has seven equal sectors and five marked sectors, matching 5/7 exactly.

Replace only en.8.lead with 'When the numerator and positive denominator are equal, the fraction is 1.' via changes key en.8.lead in all three English editions; keep the formula 1=3/3=5/5, block rule, cue, takeaway, Chinese text, card count and layout unchanged.
Preserve the historical review and append verified current hashes with the prior commit.

All eight cards in each of the six editions were inspected at original and phone scales, plus the twelve preview sheets and the gallery figure. English Douyin, WeChat, and Xiaohongshu cards 01–08 show crisp dark-green-on-cream text, the correctly stacked fractions, clear 7-sector/5-shaded diagram with 5/7 label, numbered worked-example steps, practice formula 1−2/5=?, red wrong-method and green correct-method feedback, simplification formula, and recap 1=3/3=5/5; footers carry the edition-specific platform, 上海初高中数学直通车 or 初高中数学, and exact ID with counters 01/08–08/08, with no overlap, collision, clipping, or illegible labels. Chinese Douyin, WeChat, and Xiaohongshu cards 01–08 show the same mathematics and labels, with the 5/7 circle and 5/7 label, clear stacked fractions, and exact footers 抖音 @emptyandbetter, 微信 ID: emptyandbetter, and 小红书 ID: 575281238 respectively. Chinese card 1 has a large middle gap noted also by the manifest maxGap 376; the English cover and card 3 have smaller gap warnings (196/217), but these are spacing observations, not clipping or overlap. Preview sheets confirm card order, counters, and footer accounts, but their downscaled glyphs were not treated as card defects. The gallery-only fig-01 shows seven equal bar segments (2 dark green, 3 reddish-brown, 2 pale), equation 2/7+3/7=5/7, strong contrast, and no crop; it has no card header/footer because it is archive enrichment and is not referenced by any card or note.html.

Human visual review NOT_RUN. Publication unchanged.
