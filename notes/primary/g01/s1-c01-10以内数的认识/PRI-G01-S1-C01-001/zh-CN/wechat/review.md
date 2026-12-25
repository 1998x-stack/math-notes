# Editorial revision: PRI-G01-S1-C01-001

Original zh-CN/xiaohongshu cover PNG had a 525px inter-section gap per manifest. Replace the abstract sequence with ten counters, each paired with its number in two rows of five. This is a proposed composition repair; inspect the newly exported cover before claiming visual improvement.

Edition: zh-CN/wechat

- Content SHA-256: 5cf0faccc2133db1c84dcc8d7205d8f9f543de49a86861a742aa3ee5e3e870fa
- HTML SHA-256: 649e1c25f6e9c20a297e15b861e22c341f66332da39ec6390ef4775f0c49999f
- PNG manifest SHA-256: 7cb453d0f1e0caafd3411d1d5b6c8f92d5ec1801aaecf4cc7da6d0e2e6d97a1e
- Prior review SHA-256: 41add3f4586bd95bba18ab6964d46a37ee01da765fcf3b8a19c5544f1cc12114 (historical only; available in Git)
- Schema, bilingual structure, communication and deterministic browser export: PASS.
- Independent math agent on revised assets: NOT_RUN. Editorial findings above are not human approval.
- Human visual and cross-edition visual review: NOT_RUN.
- Publication remains reviewing; math and visual pending.


## Pi 双语修订记录 · PRI-G01-S1-C01-001 · wechat-zh-cn

- 改动　第2页“一一对应”的原结论只说明每个物体配一个数，未排除两个物体共用同一个数，概念不完整；改为物体与数双向各配一个。第5页的引导语、要点和提示语三处重复“指一个，数一个；别漏掉”；现将引导语改为“每个点代表一颗星星，数一数”，计数方法仍保留在要点与提示中，且不泄露答案。
- 演算　逐页核验：封面两行各5个点，5+5=10，标号1到10；第2页5个点标1到5，没有重复；第3页4个点对应1到4；第4页2×3=6个点，逐个点数得6；第5页8个点，练习页未给出答案；第6页1到8共8个，与第5页一致。第2页修改后的结论同时说明每个物体和每个数都只用一次；第5页只删除重复提示，保留计数方法。
- 另一次模型复核　逐页核算：封面 2×5 共 10 个点并依次标 1–10；一一对应页有 5 个点，配 1–5，每个点与每个所用的数各对应一次；数到最后一个数页有 4 个点、数列 1,2,3,4，结论为 4；例题有 2×3 共 6 个点，点数 1–6，结论 6；练习页有 8 个点，问共有几颗星，前页没有原样给出该题答案，反馈页逐数 1–8 得 8，正确。中英文数量、答案、术语及单位无冲突。对照原题，练习页导语删去了“指一个，数一个；别漏掉”，但 takeaway 和 cue 仍保留“从左到右，指一个，数一个；一个也不漏”，关键方法未遗失；一一对应页补充“每个数只配一个物体”，与图中所用 1–5 及计数语境一致。阅读稿独有的“例如5个点依次配1–5”及“最后一个数就是总数”等说明，在公式、讲解或结论中均有对应。gallery_alt 所述“十个圆点依次标1至10”与封面 MathML 的十个编号点在数学内容上相符；未据此确认像素或实际排布外观。未发现实质缺陷。
- Skill 构建、DOM 边界、PNG 清单及 ZIP 校验通过。人工视觉检查 NOT_RUN。保留 reviewing。


## Pi 双语修订记录 · PRI-G01-S1-C01-001 · wechat-zh-cn

- 改动　第 3 页中英文 takeaway 只写“全部数完 / After counting every object”，缺少“每物只数一次、不遗漏”这一必要条件，存在重复点数仍称“数完”的反例。两语同步改为明确该条件后再断言最后一个数为总数；公式、数字序列、页数均未改动，其余页面无关键缺陷。
- 演算　4 个点若数成 1,2,3,4,5（重复数了一个点），每个点都数到过，但最后一个数是 5 而不是 4；所以只写“全部数完”不充分，必须从 1 起、每个物体只数一次且不遗漏，最后说出的数才是总数。练习页 8 个点按此规则数到 1,2,3,4,5,6,7,8，最后一个数为 8，与反馈页答案 8 一致；练习页本身未给出 8，不泄题。
- 另一次模型复核　逐页核算：封面为2行×5列共10个点，依次标1—10，结语“一共有10个点”正确；一一对应页5个点各配1—5，方法“不重复、不遗漏”正确；方法页4个点依次对应1、2、3、4，故最后数到4即总数4；例题为2行×3列共6个点（代表6个苹果），点数1—6、总数6正确；练习页8个点且未在前页给出答案，提问“一共有几颗星”无偷换条件；反馈页给出1—8并答8颗，与8个点一致，检查条件仍为每个点只数一次、不重复不遗漏。中英文标题、点数序列、结论、适用条件（从1顺序点数、每个物体一次且全部数到、最后数为总量）一致，无单位问题。原稿方法页结论较简略，改写后补充了“每个物体只数一次、不遗漏”的条件，关键推理未遗失。阅读稿字段为空，无额外独有讲解可遗失；gallery_alt数学内容仅为十个点标1—10，与封面数量一致。未发现实质数学缺陷。
- Skill 构建、DOM 边界、PNG 清单及 ZIP 校验通过。人工视觉检查 NOT_RUN。保留 reviewing。
