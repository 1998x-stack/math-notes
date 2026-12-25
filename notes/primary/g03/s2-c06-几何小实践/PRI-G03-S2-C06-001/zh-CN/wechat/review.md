# Editorial revision: PRI-G03-S2-C06-001

Area measures a planar region or a specified surface. Fair counting requires congruent unit squares covering the region without gaps or overlapping interiors. Cut-and-rearrange preserves area when all pieces are retained without overlap. A worked comparison demonstrates this distinction.

Edition: zh-CN/wechat

- Content SHA-256: 7266b0085c369369a97e0a23983573928105f9fd001176dd1f9d88cc23c795fc
- HTML SHA-256: ab17c2b4798aa4accc2af59972d6cf0d0180ff77f7b0b9e4805259d44121ad07
- PNG manifest SHA-256: 1f9516e5cbdc8ab56d01bc43e655b4df1166a0598837adc9fad9b5ba57500667
- Prior review SHA-256: 1521a9a155b2dc74bbb72ae5163820590b4227b05f1645f7ba0cef8aefe5c6ed (historical only; available in Git)
- Schema, bilingual structure, communication and deterministic browser export: PASS.
- Independent math agent on revised assets: NOT_RUN. Editorial findings above are not human approval.
- Human visual and cross-edition visual review: NOT_RUN.
- Publication remains reviewing; math and visual pending.


## Pi 双语修订记录 · PRI-G03-S2-C06-001 · wechat-zh-cn

- 改动　第7页源稿 takeaway 只说明同样大的方格才能公平比较，未给出比较后的核心结论；阅读稿已有更完整的表述。本次将其改为“用同样大的方格铺满，格数越多，面积越大”，英文同步为“Cover with equal unit squares; more squares mean greater area.”，与第7页 lead 的铺满、无重叠、无缝隙条件衔接，且不新增数字。其余页的例题、练习、答案与剪拼条件核验无误，不作改动。
- 演算　第3页：3行，每行4格，3 × 4 = 12个面积单位；第5页练习：2行，每行5格，2 × 5 = 10个面积单位；第6页的算式 2 × 5 = 10 与第5页的条件一致，单位统一。第4页剪拼过程中保留全部小块且不重叠、不留缝，因此面积不变。第7页比较面积时须用同样大的单位方格铺满，格数越多面积越大。
- 另一次模型复核　逐页核算未发现实质数学缺陷。第1页明确区分面积与周长，无数值结论。第2页面积定义适用于平面图形或物体表面；“一图形完全覆盖另一图形且有余量，则前者面积更大”是成立的比较条件，中英文一致。第3页图参数为3行4列，每行4个单位方格，共3×4=12个面积单位，与算式、结论一致。第4页剪拼结论成立：两块全部保留、不重叠、不留缝时，总面积等于原长方形面积，条件已写明。第5页练习为2行、每行5格，答案应为10个同样大小的面积单位，且该页未提前给出答案；第6页用2×5=10作答并给出“10个面积单位”，MathML标签与数值正确，行×列关系与第5页一致，关键推理足以读懂。第7页在“同样大的方格”及“铺满、不重叠、不留缝”条件下，格数越多面积越大，结论和适用条件完整。中英文术语、图形行列参数、单位及结论相符；阅读稿新增的铺方格比较例子、逐行解释和单位正方形限定均不与卡片冲突，其关键条件在卡片中仍有保留。原稿末页“同样大的方格才能公平比较”虽改写为“格数越多，面积越大”，但“统一面积单位/同样大的方格”的条件仍在导语和结论中，没有偷换条件。gallery_alt仅核算说明文字：4列3行等大单位正方形及3×4=12均正确，未据此确认图像像素或实际几何。
- Skill 构建、DOM 边界、PNG 清单及 ZIP 校验通过。人工视觉检查 NOT_RUN。保留 reviewing。


## Pi 双语修订记录 · PRI-G03-S2-C06-001 · wechat-zh-cn

- 改动　第2页中文总结“完全覆盖且有多余时，面积更大”缺少比较对象，改写为明确说明一个图形完全盖住另一个且多出部分时面积更大；同页英文定义把面积说成“Area measures a flat region or a specified surface”，未对应“大小，叫作面积”，改为直接定义面积的英文句子；英文总结“Complete coverage with extra area shows which is larger”表述残缺，改为显式条件句。第3页英文提示“Cover without overlaps”漏译“铺满”和不留缝，改为“Cover fully, with no gaps or overlaps”，与中文及第7页比较规则一致。未改动图形、公式、区块结构或答案。
- 演算　例图3行、每行4个单位方格，且铺满无重叠，故面积是3×4=12个面积单位；练习为2行、每行5个单位方格，故2×5=10个面积单位，与答案页一致。把长方形剪成两块后全部保留且不重叠、不留缝地重拼，各块面积之和不变，所以外形可变而总面积不变。若图形A完全盖住图形B且多出面积为E的部分，则面积(A)=面积(B)+面积(E)&gt;面积(B)，修订后的比较表述成立。
- 另一次模型复核　逐页核算：例题面积格为3行×4列，3×4=12，故为12个面积单位；练习图为2行×5列，只提问不泄答，后页给出2×5=10及“10个面积单位”，答案与题设一致；每格等大且按单位方格计数，单位无误。重叠比较中“完全盖住且有多出部分”对应严格面积更大；若仅相等覆盖则不大于，表述已含此边界。剪拼说明保留全部小块且不重叠、不留缝，故面积不变；若重叠或留缝则结论不成立，条件充分。中英文在定义、行列表述、条件、结论、答案及单位上对应；修订后的表述比原题更明确，未遗失原题条件。MathML结构及2×5=10正确。gallery_alt中的“4列3行、3×4=12”数学上正确，但不据此确认图形像素。
- Skill 构建、DOM 边界、PNG 清单及 ZIP 校验通过。人工视觉检查 NOT_RUN。保留 reviewing。
