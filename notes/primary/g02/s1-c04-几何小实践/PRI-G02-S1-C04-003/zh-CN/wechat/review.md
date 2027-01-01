# Editorial revision: PRI-G02-S1-C04-003

The intervals are 0°<θ<90° and 90°<θ<180°. All three endpoints are excluded; do not classify 0° as a positive angle.

Edition: zh-CN/wechat

- Content SHA-256: 2486cfb2c7da74ce6dd2a74bfee5da99f5954b9215991d87f9ee37fc51abc083
- HTML SHA-256: 004b9b5296139c8239ade9327b17d837cfdb53df92af9e1751ec1e335c8cf09f
- PNG manifest SHA-256: 7e7859a291740917dc48fd00cc0d2e33bb96ba63023bce095f1fc31ef711e04f
- Prior review SHA-256: 6b84ccc6379938afe3c32e87f529d3e5a35a12693e3716c6202453739d5a8818 (historical only; available in Git)
- Schema, bilingual structure, communication and deterministic browser export: PASS.
- Independent math agent on revised assets: NOT_RUN. Editorial findings above are not human approval.
- Human visual and cross-edition visual review: NOT_RUN.
- Publication remains reviewing; math and visual pending.


## Pi 双语修订记录 · PRI-G02-S1-C04-003 · wechat-zh-cn

- 改动　第1页封面没有配图，阅读稿却用“这个角/this angle”设问，指代无对象；源稿导语也只说“做标准”，未直接说明按直角大小分类。第4页练习的阅读稿步骤只说“对齐顶点和一条边，再判断角的大小”，未明确要与三角尺的直角比较；源稿导语需补足“顶点和一条边对齐直角”的比较方法。此次只改这两页的中英文 lead，保持原题、图形、区块和数字不变，并在字符上限与原稿可再用字数内压缩或等量替换。
- 演算　验证：第3页例角AOB中，OA=(4,0)，OB=(3,3)，cos∠AOB=12/(4×3√2)=1/√2，所以∠AOB=45°&lt;90°，是锐角。第4页练习角中，OA=(4,0)，OB=(-3,3)，cos∠AOB=-12/(4×3√2)=-1/√2，所以该角为135°，满足90°&lt;135°&lt;180°，是钝角；第5页补出的OC与OA成90°，OB落在直角AOC外侧，与135°答案一致。第6—7页边界题中，0°不满足锐角条件0°&lt;θ&lt;90°，90°是直角，180°是平角，所以三者都不是锐角或钝角。
- 另一次模型复核　逐一核算：概念图 OA=(4,0)、OC=(0,4)，点积为0，∠AOC=90°；例图 OA=(4,0)、OB=(3,3)，cos∠AOB=√2/2，∠AOB=45°，满足0°&lt;45°&lt;90°，且OB位于直角内部，判为锐角正确；练习题 OA=(4,0)、OB=(-3,3)，点积-12、模长4与3√2，cos∠AOB=-√2/2，∠AOB=135°，满足90°&lt;135°&lt;180°，判为钝角正确，答案页补出的OC=(0,4)与OA垂直，135°边确在90°范围外。边界题代入0°、90°、180°：均不满足0°&lt;θ&lt;90°或90°&lt;θ&lt;180°，故“都不是”正确；总结中的开区间范围准确。中英文结论、角度数值与单位一致；修订后的练习引导语补充“顶点和一条边对齐”，阅读稿也保留该条件，未丢原题“先与直角比较”的要求，并补充直角为90°的基准说明。gallery_alt中“斜边落在直角里面，组成锐角”的数学关系与45°例图一致；颜色及像素不作确认。未提供MathML公式，未发现术语、适用条件或答案引用方面的实质缺陷。
- Skill 构建、DOM 边界、PNG 清单及 ZIP 校验通过。人工视觉检查 NOT_RUN。保留 reviewing。


## Pi 双语修订记录 · PRI-G02-S1-C04-003 · wechat-zh-cn

- 改动　第6页的练习卡“角的边界”的 takeaway 原文为“端点不能算在范围内。”，这直接给出了第7页答案“都不是”的判断依据，属于提前泄题。本次仅将该提示改为中性方法提示“逐个对照锐角、钝角的定义。”，并同步修改英文对应提示；不改变题目、图形或结论。
- 演算　锐角满足0°&lt;θ&lt;90°，钝角满足90°&lt;θ&lt;180°；因此0°、90°、180°这三个角中既没有锐角，也没有钝角。练习角∠AOB的顶点O为(4,1)，A为(8,1)，B为(1,4)：向量OA=(4,0)，OB=(-3,3)，夹角为135°，满足90°&lt;135°&lt;180°，所以是钝角；它与直角对照时，另一条边落在直角外侧。
- 另一次模型复核　逐项核算：直角页 OA=(4,0)、OC=(0,4)，点积为0，确为90°。例：OB=(3,3)，OA·OB=12，|OA|=4，|OB|=3√2，故 cos∠AOB=√2/2，∠AOB=45°；45°位于0°与90°之间，确为锐角且落在直角内。练习q1：OB=(-3,3)，OA·OB=-12，|OB|=3√2，故 cos∠AOB=-√2/2，∠AOB=135°，确为钝角；答案页以OC=(0,4)给出90°参照，135°在90°与180°之间且在90°直角扇形外，结论正确。边界题中，0°不满足锐角“&gt;0°”，90°为直角，180°为平角，均非锐角或钝角；总结页给出锐角0°&lt;θ&lt;90°、钝角90°&lt;θ&lt;180°，限定完整。中英文结论、范围及单位一致；q1未在前页原样解答，前页仅给出不同的45°锐角示例。当前稿对原稿两处takeaway的改写未丢失端点解释，答案页仍明确“不包括这些端点”。无MathML或额外阅读稿条件需要核对；gallery_alt除颜色外的数学描述与45°角位于直角内一致，颜色与像素不据数学数据判定。
- Skill 构建、DOM 边界、PNG 清单及 ZIP 校验通过。人工视觉检查 NOT_RUN。保留 reviewing。

## Pi 复核确认 · PRI-G02-S1-C04-003 · wechat-zh-cn

- 现状核对　队列仍标 blocked（unresolved review disagreement），历史异议称封面定义“比直角小的是锐角，比直角大的是钝角”会把0°误判为锐角、180°误判为钝角且与边界页冲突。当前 HEAD（041443848c）封面已改为“先和直角比较，再检查角的大小范围。/ Compare with a right angle, then check the angle's range.”，不再作错误全称判断；第8页总结明确“锐角：大于0°，小于90°；钝角：大于90°，小于180°。”，第6—7页边界题答案“0°不是锐角；90°是直角；180°是平角。”一致；无 reading-edition 残留，六版 build(content.json)==note.html，布局、通信、parity、PNG 清单与 ZIP 校验通过；tools/verify_repair_topic.py --allow-noop 输出 `"ok": true`，属陈旧标签，无需改内容。
- 演算　直角图 O(2,1)、A(6,1)、C(2,5)：OA=(4,0)、OC=(0,4)，点积0，∠AOC=90°。例 O(2,1)、A(6,1)、B(5,4)：OA=(4,0)、OB=(3,3)，∠AOB=45°（cos=3/(√2·? 计算 (4,0)·(3,3)/(4·3√2)=12/(12√2)=1/√2 →45°），在直角内，是锐角。练习 O(4,1)、A(8,1)、B(1,4)：OA=(4,0)、OB=(-3,3)，点积=-12，cos=-12/(4·3√2)=-1/√2 →135°，大于90°且小于180°，是钝角；答案图以 C(4,5) 作90°基准，OB 落在直角外。边界：0°不是锐角（锐角要求>0°），90°是直角，180°是平角（钝角要求<180°），三者在锐角/钝角中无；锐角0°<α<90°、钝角90°<α<180°正确。
- 独立复核　中英文六版结构、数值、公式、图形坐标/约束与文本一致；无阅读稿漂移；不修改 publication.json（保持 reviewing）；人工视觉审查 NOT_RUN，现有 PNG 来自 Skill export.py。


## Snowball asset binding · 389cb1a4ec5643e592545d17782a3800

The preceding asset hashes identify historical revision `a3d2c2ef9f51d99fcb9b1963ed54e10e47ad68ab`. The following digests identify this edition for the current review. Publication and human approval are unchanged.

- Content SHA-256: d1e8dda1994dff71521489ae34850115ca2312af1f085546afdc768b71631943
- HTML SHA-256: fb0b76a46032dfb3b158402c899f6a695321fb339e68eb9ecc999e16873c098c
- PNG manifest SHA-256: 1b6b774ac023cf0d98571172a95d63ea658c615c0b121c46e027e31f56ae4bba


## Snowball · PRI-G02-S1-C04-003 · 389cb1a4ec5643e592545d17782a3800

Independent checks: acute is exactly 0°<θ<90° and obtuse 90°<θ<180°, so 0°, 90°, 180° are excluded and correctly classified as none/right/straight respectively. Boundary probes 1° and 89° satisfy acute, 91° and 179° satisfy obtuse, while 0°, 90°, 180° satisfy neither open interval. Card 1/2: O(2,1), A(6,1), C(2,5) give OA=(4,0), OC=(0,4), OA·OC=0, hence 90°; scene scale is 50 px/unit, clip x=205..555 y=68..368, with all markers/strokes well inside (C at y=118, marker top y=112). Card 3: O(2,1), A(6,1), B(5,4) give OA=(4,0), OB=(3,3), OA·OB=12, cos∠AOB=12/(4·3√2)=1/√2, so 45°; the rendered arc runs from (333,318) to (324.799,298.201) about O=(305,318), radius 28, exactly 0° to 45°. Card 4/5: O(4,1), A(8,1), B(1,4), C(4,5) give OA=(4,0), OB=(-3,3), OA·OB=-12, cos=-1/√2, so 135°; OC=(0,4) is perpendicular to OA, and the arc from (358,318) to (310.201,298.201) about O=(330,318), radius 28, spans exactly 0° to 135°, crossing the 90° vertical reference at (330,290). Their clip x=130..630 y=68..368 gives generous margins for all endpoints and markers. Practice q1 has answer only on the immediately following card 5, and depth-q1 answer only on card 7; card 4/6 text gives method cues without naming the answers. Same-language content, figure coordinates, constraints, intervals, cues and translations match across all three platforms, with only the platform footer differing. All six HTMLs reproduce the same verified SVG geometry and localized SVG title/ARIA text (English 'Composite mathematical diagram', Chinese '数学组合图形').

Replace card 1 in both languages with the complete card objects supplied as pages en.1 and zh-CN.1, adding a rendered right-angle benchmark figure_scene (O(2,1), A(6,1), C(2,5), segments sOA/sOC, right-angle marker r1, perpendicular constraint, bounds [0,7,0,6]) and merging the existing range-check wording into the lead so the cover evidence figure fits. Preserve the cover title, eyebrow, cue, takeaway, purpose and all mathematics; remove the redundant text block whose condition is retained in the lead. Apply identically to all three platforms.
Replace card 2 in both languages with the complete card objects supplied as pages en.2 and zh-CN.2, keeping points O(2,1), A(6,1), C(2,5), segments sOA/sOC, right-angle r1 and the perpendicular constraint unchanged, and changing only figure_scene.bounds to [0,7,0,6]. Apply identically to all three platforms.
Replace cards 3 and 5 in both languages with the complete card objects supplied as pages en.3, zh-CN.3, en.5 and zh-CN.5: remove the right-angle object r1 from these two figure_scene objects while retaining points O/A/B/C, segments sOA/sOC/sOB, angle arc g1, the perpendicular constraint and the angle_degrees constraints 45° and 135°. Card 2 alone keeps the right-angle square marker, so the benchmark is still taught without colliding with an angle arc. Apply identically to all three platforms.
Preserve the historical review and append verified current hashes with the prior commit.

Across all 48 full-resolution cards, typography, degree symbols, arrows, Chinese glyphs and footer IDs are sharp with strong dark-green-on-cream contrast. Page 1 in all six editions has the right-angle cover diagram with square corner mark; English title wraps cleanly on two lines and Chinese on one. Page 2 has the same right-angle diagram, caption and two concept blocks, all unclipped. Page 3 shows the 45° ray strictly inside the right angle with a clean arc. Page 4 shows the unlabeled 135° practice angle and arc, with no answer wording; Chinese card 4 has generous blank lower space and the manifest's 196 px advisory gap but no collision, clipping or overlap. Page 5 shows the 135° arc crossing the vertical reference ray and no right-angle square mark, so there is no proof-mark collision; all legible. Page 6 is an intentionally sparse boundary prompt; page 7 an intentionally sparse 'None of them' answer; page 8 has two open-range blocks and correct limit takeaway, all visible. No card shows text/ray collisions, cropped glyphs, or overlapping footer text. Preview sheets corroborate the same titles, counters and footers at phone/thumbnail scale; their downscaled artifacts are review-aid only. The gallery-only fig-01 inspection record shows clean axes, green diagonal and rise/run box with no labels or clipping, consistent with its acute-angle alt text; it is absent from all cards. One split-pass wording described the English WeChat card 5 arc as a quarter-circle, but the HTML path and the other five pass records establish the actual 135° arc, so this is reconciled as wording rather than a candidate defect.

Human visual review NOT_RUN. Publication unchanged.
