# Automated bilingual bundle review (human approval NOT_RUN)

Topic: SUP-CRS-008

Edition: douyin-zh-cn

Fingerprint: 36b7c8c9681332120684f21f5a270a6f107bc7ad6beb1fa577ec3a6a737df9a4

Bilingual bundle hash: 61af76c217a799d4688d2de45b3dc65cc8f437d83d9431ec8ea850724bf0684c

## Independent math agent (both languages)

{
  "verdict": "pass",
  "checked_languages": [
    "zh-CN",
    "en"
  ],
  "checked_pages": [
    1,
    2,
    3,
    4,
    5,
    6
  ],
  "issues": [],
  "evidence": [
    "Page 1: cover claim matches the lesson: residuals inside the observed range do not establish validity outside it; no numerical or source claim.",
    "Page 2: residual definition r = y − p is correct in both languages; the caveat that residuals near 0 only describe observed-data fit and do not prove outside validity is mathematically sound.",
    "Page 3: independently checked y=2x+1 at x=0,1,2 gives y=1,3,5, so all three residuals are 0; at x=10 the line gives y=21, and x=10 is outside the observed interval [0,2]. Both languages state the same points, formula, values and interval.",
    "Page 4: x=12 lies outside [1,5]; the exercise correctly asks for a judgment plus missing evidence rather than an unsupported numerical prediction. q1 is unique and the answer is not on the practice page.",
    "Page 5: answer_to q1 follows immediately; it correctly identifies treating an extrapolated value as reliable as the error, not substitution itself. The English 'call it a guess' block conveys the Chinese '标明不确定性' caveat, and both languages require checking assumptions/outside evidence.",
    "Page 6: the three-item checklist (residuals, assumptions, outside evidence) is consistent with pages 2–5; 'correlation is not causation' is correctly scoped as a modelling assumption caution.",
    "Both languages preserve page order, purposes, formulas, numerical data, interval endpoints, answer linkage, and the student-feed teaching sequence. No figures are used, so there are no figure-label or geometry claims to verify; the source is treated as an editorial cross-level supplement, not official curriculum coverage."
  ]
}

## Visual review (this edition)

{
  "verdict": "pending",
  "issues": [],
  "evidence": [
    "NOT_RUN: visual review explicitly skipped for production"
  ]
}

## Cross-edition comparison (first edition reviewer)

{
  "verdict": "pending",
  "issues": [],
  "evidence": [
    "NOT_RUN: visual review explicitly skipped for production"
  ]
}

## Limits

Agent review is not human proof or platform testing. Publication review fields remain pending until an editor confirms them.

## Pi 双语修订记录 · SUP-CRS-008 · douyin-zh-cn

- 改动　解决历史异议：第3页 takeaway 改为“三个零残差只说明三个观测点在线上，不证明其他位置的预测可靠。/ Three zero residuals show only that these observations lie on the line; predictions at other points are not guaranteed.”，删除“只支持区间[0,2]”的过强推广；第4页练习 takeaway 与第5页反馈 lead 的“观测区间”改为“给定范围”，中文第5页为“x=12 在给定范围 [1,5] 外。”、英文“x=12 is outside the given range [1,5].”；吸收阅读稿：封面问题导入并新增“图 1｜实点 (0,1)、(1,3)、(2,5)；外推点 (10,21) 为空心。/ Fig. 1 | Solid dots (0,1),(1,3),(2,5); hollow (10,21).”block（清除 text_only_cover、归档 illustrations.json sha256 3170b158…）；第2页残差 block 补入 y=5、p=4.8 残差0.2示例；第6页 takeaway 吸收“小残差只反映已观测数据的拟合，外推必须检查模型假设、额外证据及不确定性。”并压缩英文 block 修复布局。六版重新导出，布局、通信、parity、audit、PNG 清单与 ZIP 校验通过。
- 演算　残差 r=y−p，y=5、p=4.8 时 r=0.2；直线 y=2x+1 在 x=0,1,2 分别给1,3,5，与三点一致故残差均为0；x=10 时模型值21，且10∉[0,2]。零残差仅说明三个观测点在线上：反例 f(x)=2x+1+100x(x−1)(x−2) 在x=0,1,2处值仍为1,3,5，但 f(0.5)=2+100×0.5×(−0.5)×(−1.5)=39.5，模型值为2，故区间内未观测位置也未必可靠。练习 x=12∉给定范围[1,5]，不能直接视为可靠预测，需检查假设并补充范围外数据或标明不确定性；答案仅在第5页未提前泄露。
- 独立复核　中英文六版结构、数值、公式与MathML一致；build(content.json)==note.html，无 reading-edition 残留；tools/verify_repair_topic.py SUP-CRS-008 输出 `"ok": true`；DOM 布局、communication、parity、audit、PNG 清单与 ZIP 校验通过；illustrations.json 哈希与 figures/fig-01.png 一致；未改动 publication.json（保持 reviewing）；人工视觉审查 NOT_RUN，现有 PNG 来自 Skill export.py。
