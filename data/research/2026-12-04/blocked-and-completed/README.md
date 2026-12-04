# 2026-12-04 已完成 Notes 与 BLOCKED 队列预审

## 环境及范围

Git 资产核查基线 `1a8b6180ce97caf699a7c2adce8c986e0c16c779`，G01/G02 tree 未截断。后续 main 已达 `e19551655773ec7501ad3081286d8f1878b87fed`，新增 40 个提交，比较中观察到 notes/audit 变化。远端修复分支隔离，未假定本地 controller 已停止。Desktop Commander 设备离线：未发 TERM、未核实 PID、finished、SQLite、checkpoint、usage 或本地 seal；未启动队列。原 39 BLOCKED 是历史基线，不是实时统计。

## A：7 个完成主题，42 版本

基线 Git tree 各版五项文件（content.json、note.html、review.md、publication.json、png/manifest.json）及以下 PNG 数均存在。中文小红书 manifest PASS，封面均有 large inter-section gap 警告；其他五版只核查文件存在。未完成逐卡数学、双语、PNG 解码、视觉、usage 复核，不可标记 published。以下 NOT_RUN 不等于失败或 PASS。

| ID | zh-xhs | zh-douyin | zh-wechat | en-xhs | en-douyin | en-wechat | PNG/版 | 封面 maxGap (zh-xhs) |
|---|---|---|---|---|---|---|---:|---:|
| PRI-G01-S2-C06-002 | PASS manifest only | NOT_RUN | NOT_RUN | NOT_RUN | NOT_RUN | NOT_RUN | 7 | 661 |
| PRI-G01-S2-C07-001 | PASS manifest only | NOT_RUN | NOT_RUN | NOT_RUN | NOT_RUN | NOT_RUN | 6 | 451 |
| PRI-G02-S1-C02-003 | PASS manifest only | NOT_RUN | NOT_RUN | NOT_RUN | NOT_RUN | NOT_RUN | 6 | 588 |
| PRI-G02-S1-C02-004 | PASS manifest only | NOT_RUN | NOT_RUN | NOT_RUN | NOT_RUN | NOT_RUN | 5 | 451 |
| PRI-G02-S1-C03-001 | PASS manifest only | NOT_RUN | NOT_RUN | NOT_RUN | NOT_RUN | NOT_RUN | 10 | 588 |
| PRI-G02-S1-C03-002 | PASS manifest only | NOT_RUN | NOT_RUN | NOT_RUN | NOT_RUN | NOT_RUN | 5 | 379 |
| PRI-G02-S1-C06-001 | PASS manifest only | NOT_RUN | NOT_RUN | NOT_RUN | NOT_RUN | NOT_RUN | 6 | 588 |

PRI-G02-S1-C06-001 中英文小红书版逐卡抽查：搭配的 2×3=6 和 3×2=6 正确，双语枚举一致；原主题包含付费、图示法、倍及两步计算，目前只覆盖搭配，建议完善主题范围。未改内容。

## B1：9 个 repair-budget

Git 基线六版槽位未见成品。以下失败原因来自用户提供的本地记录，未重新执行；本次新增显式 --repair 和 --candidate 恢复入口。

| ID | 历史原因 | 定向修复建议 | 实测门禁 |
|---|---|---|---|
| PRI-G01-S2-C06-001 | 位置映射、角/corner、超纲分类 | 恢复映射；统一顶点术语；限于具体形状特征 | NOT_RUN |
| PRI-G01-S2-C06-003 | 未定义等腰直角三角形、标签隐藏 | 使用已定义术语；显示 A/B/C/D 而不泄题 | NOT_RUN |
| PRI-G02-S1-C02-001 | 乘号读法、断言过强、组数顺序、P overflow | 命名乘号；限定本课等量组模型；3 groups of 4 与 3×4 对齐；拆卡 | NOT_RUN |
| PRI-G02-S1-C02-002 | practise 6 more 歧义 | practise the 6 times table | NOT_RUN |
| PRI-G02-S1-C02-005 | 倍概念直译、缺因数问法 | N times as many as，明确标准量和比较量 | NOT_RUN |
| PRI-G02-S1-C04-001 | ∠AOB/O 标签和方向、H2/P overflow | 对齐顶点与射线，保留方向条件，拆卡 | NOT_RUN |
| PRI-G02-S1-C04-002 | 87.6° 近直角、缺三角板示意、P overflow | 明显非直角对照，真实对齐示意，拆卡 | NOT_RUN |
| PRI-G02-S1-C04-003 | H2/P overflow | 保留数学条件，缩短或拆分卡片 | NOT_RUN |
| PRI-G02-S1-C05-001 | 地图左西条件丢失、H2/P overflow | 上北地图下左西条件；双语对齐，拆卡 | NOT_RUN |

不得降低 audit 阈值；字符预算只是预检，未取得改前/改后真实 Chromium maxGap 或溢出数据。

## B2：30 个 seal-blocked

均存在六版五项文件及下列每版 PNG 数，非本地 seal 或文件完整性证明。先 inspect-existing；仅原始 seal、原始 ready 和磁盘 inventory 完全匹配且资产通过检查方可 recover-seal。无可信 seal、历史来源异常或半成品需要另行复核及用户决策，不覆盖，不自动归档。

| ID | PNG/版 | 分类 | 动作 | 用户决策 |
|---|---:|---|---|---|
| PRI-G01-S1-C01-001 | 6 | 既有资产待验证 | inspect；可信原 seal 匹配才恢复 | 无 seal 或来源异常时需 |
| PRI-G01-S1-C01-002 | 8 | 既有资产待验证 | inspect；可信原 seal 匹配才恢复 | 无 seal 或来源异常时需 |
| PRI-G01-S1-C01-003 | 5 | 既有资产待验证 | inspect；可信原 seal 匹配才恢复 | 无 seal 或来源异常时需 |
| PRI-G01-S1-C01-004 | 5 | 既有资产待验证 | inspect；可信原 seal 匹配才恢复 | 无 seal 或来源异常时需 |
| PRI-G01-S1-C01-005 | 6 | 既有资产待验证 | inspect；可信原 seal 匹配才恢复 | 无 seal 或来源异常时需 |
| PRI-G01-S1-C02-001 | 5 | 既有资产待验证 | inspect；可信原 seal 匹配才恢复 | 无 seal 或来源异常时需 |
| PRI-G01-S1-C02-002 | 6 | 既有资产待验证 | inspect；可信原 seal 匹配才恢复 | 无 seal 或来源异常时需 |
| PRI-G01-S1-C02-003 | 5 | 既有资产待验证 | inspect；可信原 seal 匹配才恢复 | 无 seal 或来源异常时需 |
| PRI-G01-S1-C02-004 | 6 | 既有资产待验证 | inspect；可信原 seal 匹配才恢复 | 无 seal 或来源异常时需 |
| PRI-G01-S1-C02-005 | 6 | 既有资产待验证 | inspect；可信原 seal 匹配才恢复 | 无 seal 或来源异常时需 |
| PRI-G01-S1-C03-001 | 5 | 既有资产待验证 | inspect；可信原 seal 匹配才恢复 | 无 seal 或来源异常时需 |
| PRI-G01-S1-C03-002 | 5 | 既有资产待验证 | inspect；可信原 seal 匹配才恢复 | 无 seal 或来源异常时需 |
| PRI-G01-S1-C03-003 | 6 | 既有资产待验证 | inspect；可信原 seal 匹配才恢复 | 无 seal 或来源异常时需 |
| PRI-G01-S1-C03-004 | 5 | 既有资产待验证 | inspect；可信原 seal 匹配才恢复 | 无 seal 或来源异常时需 |
| PRI-G01-S1-C04-001 | 9 | 既有资产待验证 | inspect；可信原 seal 匹配才恢复 | 无 seal 或来源异常时需 |
| PRI-G01-S1-C04-002 | 6 | 既有资产待验证 | inspect；可信原 seal 匹配才恢复 | 无 seal 或来源异常时需 |
| PRI-G01-S1-C05-001 | 5 | 既有资产待验证 | inspect；可信原 seal 匹配才恢复 | 无 seal 或来源异常时需 |
| PRI-G01-S1-C05-002 | 8 | 既有资产待验证 | inspect；可信原 seal 匹配才恢复 | 无 seal 或来源异常时需 |
| PRI-G01-S2-C02-001 | 7 | 既有资产待验证 | inspect；可信原 seal 匹配才恢复 | 无 seal 或来源异常时需 |
| PRI-G01-S2-C02-002 | 7 | 既有资产待验证 | inspect；可信原 seal 匹配才恢复 | 无 seal 或来源异常时需 |
| PRI-G01-S2-C02-003 | 6 | 既有资产待验证 | inspect；可信原 seal 匹配才恢复 | 无 seal 或来源异常时需 |
| PRI-G01-S2-C02-004 | 5 | 既有资产待验证 | inspect；可信原 seal 匹配才恢复 | 无 seal 或来源异常时需 |
| PRI-G01-S2-C03-001 | 5 | 既有资产待验证 | inspect；可信原 seal 匹配才恢复 | 无 seal 或来源异常时需 |
| PRI-G01-S2-C03-002 | 5 | 既有资产待验证 | inspect；可信原 seal 匹配才恢复 | 无 seal 或来源异常时需 |
| PRI-G01-S2-C03-003 | 5 | 既有资产待验证 | inspect；可信原 seal 匹配才恢复 | 无 seal 或来源异常时需 |
| PRI-G01-S2-C04-001 | 8 | 既有资产待验证 | inspect；可信原 seal 匹配才恢复 | 无 seal 或来源异常时需 |
| PRI-G01-S2-C04-002 | 7 | 既有资产待验证 | inspect；可信原 seal 匹配才恢复 | 无 seal 或来源异常时需 |
| PRI-G01-S2-C04-003 | 7 | 既有资产待验证 | inspect；可信原 seal 匹配才恢复 | 无 seal 或来源异常时需 |
| PRI-G01-S2-C05-001 | 6 | 既有资产待验证 | inspect；可信原 seal 匹配才恢复 | 无 seal 或来源异常时需 |
| PRI-G01-S2-C05-002 | 6 | 既有资产待验证 | inspect；可信原 seal 匹配才恢复 | 无 seal 或来源异常时需 |

## 代码及质量门禁

- 新增 --repair：原草稿/反馈留存、archive snapshot、明确续写预算、可选校验双语 candidate；仅 runner/Skill hash 漂移可迁移，其他输入变化拒绝。
- 新增 inspect-existing 与 recover-seal；后者仅恢复可信原 seal，不凭当前文件制造新 seal，不修改 publication。没有可信原 seal 的接纳仍待独立证据。
- 回归测试已编写，GitHub CI 结果以 PR 对应真实日志为准。本地 catalog/build_site/unittest/verify/Skill communication/build/export/audit 全部 NOT_RUN。人工审批、平台测试、真实用户反馈均 NOT_RUN。
- 未改 notes、JSONL、Skill 两镜像、审核阈值；未改变本地队列或发布状态。代码改动会改变 fingerprint，停机后先逐个处理 exhausted checkpoint，再考虑全量 sync；本任务不授权重启。
- 本次没有实际解除任何本地 BLOCKED，实时剩余数量未知。
