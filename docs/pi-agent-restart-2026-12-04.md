# Pi Agent 安全生产重启报告 · 2026-12-04

## 结论

已完成方案 A 的五项安全修复、完整离线验证和单知识点真实 canary，并按后续要求增加有界 4 并发支持。canary 通过后，全量控制器按既有 SQLite/Git 状态恢复。

这不是数学或视觉人工认证，也不代表 GitHub Pages 已部署。runner 只通过既有 Git journal 提交 `notes/` 与 `scripts/audit/`；源码修复以独立 Git commit 保存，不混入资产生成提交。未执行 merge 或社交媒体发布。

## 已实施修复

1. `tools/build_site.py`：PNG 在 SHA-256 校验后还由 Pillow 完整解码并核对格式、manifest 尺寸；损坏文件即使同步修改哈希也会被拒绝。
2. `schemas/publication.schema.json`、`tools/validate_schema.py`、`tools/build_site.py`：统一 Draft 2020-12 publication 校验与格式检查；所有状态要求完整 review 字段，published 另要求日期、Skill 版本和 math/visual 双 pass。自动上线策略保持不变。
3. `tools/catalog.py`：Git 来源 URL 精确绑定安全的 `owner/repository`、40 位 commit 和规范化 path；保留课标 URL 白名单。
4. `.github/workflows/recover-primary-topics.yml`：移除 PR 写权限执行路径，只允许在固定受信任 ref 手动 dispatch，核对 `github.sha`，无变化成功退出。未实际 dispatch 或 push。
5. 生产仪表盘：增加 `snapshot_blocked_topics`、`asset_complete_snapshot_topics`、`is_live_queue=false`，保留兼容字段并明确快照中的 0 不代表本地队列无 BLOCKED。
6. `scripts/cli.py`、`scripts/core.py`、`scripts/progress.py`：按用户要求把显式 worker 上限从 2 扩到 4，默认仍为 2，进度报告记录实际 `max_workers`；新增 4 接受、5 拒绝的回归测试。

每项均以失败回归测试开始，再最小实现至通过；新增测试位于 `tests/test_publication_schema.py`、`tests/test_source_contract.py`、`tests/test_workflows.py`，PNG 与快照回归位于 `tests/test_site.py`。

## 完整验证

安装 `.pi/skills/math-note-design/requirements-symbolic.txt`，实际 SymPy 版本为 **1.14.0**。

- catalog：1138 topics、6828 edition slots，通过。
- JSON Schema：修复后、canary 前为 1138 topics 与 396 publications，通过。
- formula tests：6/6，通过；registry `--check` 通过，2459 条公式源字符串全部登记。其中 2301 条仍为 `REVIEW_REQUIRED`，不能解释为数学认证。
- runner：原修复阶段 46/46；增加 4 并发回归后 47/47，通过。
- Skill evals：116/116，通过。
- P0 audit：成功导出到 `_p0_audit`；独立审核状态仍为 pending。
- 根测试：72/72，通过，包括损坏 PNG、统一 publication Schema、来源 URL、workflow 与快照语义回归。
- 真实 Chromium：`browser_smoke.py`、`skill_wechat_smoke.py`、`edition_matrix_smoke.py`、`recovery_browser_smoke.py`、`diagnostic_browser_smoke.py` 全部通过。

## 真实 canary

- Topic：`PRI-G02-S2-C07-001`（统计：条形统计图二）。
- 续跑前：当前 fingerprint `298c31cf…`，PENDING，attempts=0，checkpoint round=1；未重置预算或旧 checkpoint。
- 命令：`scripts/.venv/bin/python -m scripts.cli run --topic PRI-G02-S2-C07-001 --sync --concurrency 1`。
- 结果：`VISUAL_SKIPPED`，`drained=true`，`all_completed=true`，`fatal=null`。
- 本次实际新增 2 次模型调用（generate 1、review_math 1），149316 tokens；历史候选和审核缓存按既有机制复用。
- 六版均完成真实生成/修复、数学 Agent 审核、Skill HTML/PNG 导出、seal、promotion 和本地 Git 提交。
- 本地六版资产提交：`80f311c`（`notes(PRI-G02-S2-C07-001): commit six reviewed editions`）。
- `verify --topic PRI-G02-S2-C07-001`：**MATCH**，changed_topics=0。
- 六份 `publication.json` 均为 `reviewing`，`review.math=pending`、`review.visual=pending`；六份 PNG manifest 均 PASS，每版 5 张，共 30 张 PNG。
- 隔离 `_site-canary` 全站构建通过：67 topics、402 variants、2412 production PNG；六条 HTML/PNG/ZIP 路由完整。临时隔离目录已删除。
- Canary 日志：`scripts/state/bundle-v2/restart-canary-20261204T104655Z.log`。

`VISUAL_SKIPPED` 仅表示按批准策略跳过视觉 Agent；**人工视觉审核为 NOT_RUN**。数学 Agent 审核也不等于独立人工数学审核。

## 全量恢复与 4 并发

- 初始 2 并发控制器 PID 66760 曾正常恢复并复用 31 个完成项；为切换用户要求的 4 并发，已通过 SIGTERM 安全停止，fatal=null，未重置队列。
- 第一次 4 并发启动被旧 CLI 的 `{1,2}` 限制拒绝，未产生模型调用；修复和 47 项 runner 回归完成后才重新启动。
- 4 并发实测控制器 PID 73530、日志 `restart-20261204T110053Z.log`，`caffeinate` PID 73531。
- 实测 `max_workers=4`、active_topics=4、mathnotes 容器=4、heartbeat **FRESH**、fatal=null；活动主题为 `PRI-G03-S1-C06-001`、`PRI-G03-S1-C02-002`、`PRI-G03-S1-C05-002`、`PRI-G03-S1-C05-001`。
- 当时 38 个 BLOCKED 的 ID 集合与 4 并发启动前完全一致。新增的第 38 项为 `PRI-G02-S2-C06-001`，原因是 repair budget exhausted / stagnant_issues；没有自动解除或重置。
- 为避免人工提交与 runner Git journal 争用，上述实测控制器随后安全停止；停止时 BLOCKED=38、PENDING=1068、VISUAL_SKIPPED=32，fatal=null。Git 交付后以同样的 4 并发命令恢复，最新 PID/日志由下方状态文件给出。
- `caffeinate -i -s -w <controller-pid>` 随最终控制器运行，用于防止空闲休眠。手动/强制睡眠、合盖策略、断电或 Docker/网络中断仍可能暂停计算，不能宣称在真正系统睡眠中继续运行。

监控：

```bash
scripts/.venv/bin/python -m scripts.cli status
ps -p "$(cat scripts/state/bundle-v2/restart.pid)" -o pid=,stat=,etime=,command=
ps -p "$(cat scripts/state/bundle-v2/caffeinate.pid)" -o pid=,stat=,etime=,command=
tail -f "$(cat scripts/state/bundle-v2/latest-restart-log.txt)"
```

## 未解决边界

- 自动上线与 `visual=skip` 按方案 A 保留；当前公开资产仍不是人工数学/视觉认证结果。
- GitHub Pages 容量问题未解决，未迁移外部资产存储。
- 本地构建通过不代表线上已更新；push 后仍须由 Actions 和 Pages provenance 验证实际部署。
- 38 个 BLOCKED 仍保留，后续只能在各自证据和预算约束下单独处理。
