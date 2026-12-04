# Math Notes Safe Production Restart Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 修复五项已确认缺陷，在保留现有上线和视觉策略的前提下，通过真实 canary 后安全恢复 Math Notes 全量生产。

**Architecture:** 保持权威 JSONL、六版本工作流、SQLite 和 seal 不变；用共享 Schema 校验和完整 PNG 解码加强入口，收紧恢复工作流并明确快照语义。所有代码修复遵循 RED→GREEN；生产恢复使用现有显式 sync、单主题 canary 和有界后台控制器。

**Tech Stack:** Python 3.12、unittest、JSON Schema 2020-12、Pillow、Playwright/Chromium、GitHub Actions YAML、Docker、SQLite。

**Spec:** `docs/superpowers/specs/2026-12-04-safe-production-restart-design.md`

## Global Constraints

- 仅实施方案 A；保留完整资产自动上线和 `visual=skip`，不升级人工审核状态。
- 不修改 topics、既有 notes、Skill 双镜像、SQLite、seal 或审核证据；生产命令自身允许的恢复操作除外。
- 不批量解除 BLOCKED，不重置 attempts，不删除 checkpoint，不强杀正常收尾的容器。
- 不 push、merge、发布社媒或修改生产队列的 Git 分支绑定；本次源码修复留在当前工作树供审查。
- 新函数先写能因缺失行为而失败的测试，再写最小实现；每项任务结束运行相关完整测试。
- 真实生成必须保留独立数学 Agent、真实 Skill 导出、六版 seal 和 Git 审计；视觉跳过继续记录 NOT_RUN。

## Review Focus

- 损坏 PNG 同时更新 manifest 哈希：Task 1 必须以完整解码拒绝，而非只比较哈希。
- 缺 `review` 的 draft 和缺人工通过证据的 published：Task 2 必须用共享 Schema 拒绝。
- `main` 分支 URL 或错误 repo/path/commit：Task 3 必须拒绝，同时保持现有 1138 条来源有效。
- 工作流自身写入和无变化重跑：Task 4 必须消除 PR head 写权限路径并允许无变化幂等成功。
- 快照 0 与本地 47 BLOCKED 的口径冲突：Task 5 必须展示快照总数和非实时说明，不读取或伪造实时状态。
- 代码 fingerprint 改变后的旧检查点：Task 6 只能通过现有 `--sync` 兼容迁移；seal/资产不匹配时停止。

---

### Task 1: 完整 PNG 完整性校验

**Files:**
- Modify: `tools/build_site.py:40-57`
- Modify: `tests/test_site.py:101-108`

**Interfaces:**
- Consumes: `read_cards(folder: Path, manifest: dict) -> list[str]`。
- Produces: 同一接口；损坏 PNG 抛出 `ValueError`，不改变 manifest 或源资产。

- [ ] **Step 1: 写失败测试** `test_corrupt_png_with_matching_manifest_rejected`：复制 demo deck，把 `card-01.png` 截为 24 字节，更新其 manifest SHA-256，调用真实 `read_cards` 并断言 `ValueError`。
- [ ] **Step 2: 验证 RED** 运行 `scripts/.venv/bin/python -m unittest tests.test_site.TestLibrary.test_corrupt_png_with_matching_manifest_rejected -v`；预期当前实现返回文件名而测试失败。
- [ ] **Step 3: 最小实现** 在 `read_cards` 的头部/哈希检查后用 Pillow 打开每张图片，要求 `format == "PNG"`、尺寸等于 manifest，并调用 `load()` 完整解码；将异常转为带路径的 `ValueError`。
- [ ] **Step 4: 验证 GREEN** 重跑该测试及 `test_download_guard`，两项均通过。
- [ ] **Step 5: 回归** 运行 `scripts/.venv/bin/python -m unittest tests.test_site -v`；除已知的过期 `_site` 一致性失败外不得出现新失败，随后完整构建会消除该旧产物失败。

### Task 2: publication Schema 统一门禁

**Files:**
- Modify: `schemas/publication.schema.json`
- Modify: `tools/validate_schema.py`
- Modify: `tools/build_site.py:84-118`
- Create: `tests/test_publication_schema.py`

**Interfaces:**
- Produces: `publication_errors(record: dict) -> list[str]`，使用带 `FormatChecker` 的 Draft 2020-12 validator。
- Consumes: `tools/validate_schema.py` 校验全部 `notes/**/publication.json`；`build_site.publications` 在路径处理前调用同一函数并 fail closed。

- [ ] **Step 1: 写失败测试** 覆盖有效 reviewing 记录、缺 `review` 的 draft、缺 `published_at`/`skill_version` 或 review 未 pass 的 published、非法日期，以及当前仓库全部 publication 均有效。
- [ ] **Step 2: 验证 RED** 运行 `scripts/.venv/bin/python -m unittest tests.test_publication_schema -v`；预期因共享校验函数或 published 条件约束缺失而失败。
- [ ] **Step 3: 最小实现** 在 Schema 中要求 `review.math/visual/evidence`，用 `if/then` 对 published 要求日期、Skill 版本和两个 pass；实现共享 `publication_errors`，接入 CLI 和 build。
- [ ] **Step 4: 验证 GREEN** 重跑新测试及 `scripts/.venv/bin/python tools/validate_schema.py`；全部通过并报告 topic/publication 数量。
- [ ] **Step 5: 回归** 运行 `scripts/.venv/bin/python -m unittest tests.test_site tests.test_publication_schema -v`，不得出现新增失败。

### Task 3: 不可变来源 URL 精确校验

**Files:**
- Modify: `tools/catalog.py:69-78`
- Create: `tests/test_source_contract.py`

**Interfaces:**
- Produces: `validate_source(row: dict) -> None`，供 `catalog.load()` 对每条记录调用；非法来源抛出 `ValueError`。

- [ ] **Step 1: 写失败测试** 从真实 Git 来源复制记录，分别把 URL 改为 `main`、错误 commit、错误 path 和错误 repo，断言拒绝；全部现有记录必须通过。
- [ ] **Step 2: 验证 RED** 运行 `scripts/.venv/bin/python -m unittest tests.test_source_contract -v`；预期当前可变 URL 未被拒绝或校验函数不存在。
- [ ] **Step 3: 最小实现** 要求普通 Git 来源 repo 为安全的 `owner/repository`，path 为无 `..`/反斜杠的相对路径，并精确比较 `https://github.com/<repo>/blob/<commit>/<quoted-path>`；课标扩展仍走既有白名单。
- [ ] **Step 4: 验证 GREEN** 重跑新测试，再运行 `scripts/.venv/bin/python tools/catalog.py`；1138 条全部通过。
- [ ] **Step 5: 回归** 运行 `scripts/.venv/bin/python -m unittest tests.test_quality tests.test_catalog_expansion tests.test_source_contract -v`。

### Task 4: 恢复工作流权限与幂等性

**Files:**
- Modify: `.github/workflows/recover-primary-topics.yml`
- Create: `tests/test_workflows.py`

**Interfaces:**
- Produces: 仅在受信任的 `fix/recover-two-primary-topics` ref 上手动 dispatch 的写工作流；PR 仍由只读 Pages 工作流验证。

- [ ] **Step 1: 写失败测试** 断言工作流不含 `pull_request`/`github.event.pull_request`，包含 `workflow_dispatch` 和固定 `github.ref` 守卫，并在无暂存差异时成功结束而不是 `exit 1`。
- [ ] **Step 2: 验证 RED** 运行 `scripts/.venv/bin/python -m unittest tests.test_workflows -v`；预期当前 PR 触发与无变化失败被测试捕获。
- [ ] **Step 3: 最小配置修改** 改为手动 dispatch，checkout 当前受信任 ref，以 `github.sha` 核对 HEAD；保留限定 notes 路径、完整测试和分支 push，无变化时打印并 `exit 0`。
- [ ] **Step 4: 验证 GREEN** 重跑工作流测试和 `tests.test_gitignore_contract`；全部通过。不得实际 dispatch 或 push。

### Task 5: BLOCKED 快照语义

**Files:**
- Modify: `tools/build_site.py:125-142` 及 dashboard 文案
- Modify: `tests/test_site.py:40-56`

**Interfaces:**
- Produces: `production_status` 新增 `snapshot_blocked_topics`、`asset_complete_snapshot_topics`、`is_live_queue=False`；保留现有 `blocked`/`blocked_topics` 兼容字段。

- [ ] **Step 1: 写失败测试** 断言新增计数等于提交快照原始条目及六版齐全条数，`is_live_queue` 为 false，页面明确“0 不代表本地队列无 BLOCKED”。
- [ ] **Step 2: 验证 RED** 运行相关测试；预期字段或明确文案缺失。
- [ ] **Step 3: 最小实现** 在过滤前后计数，保留六版齐全后移出的既定行为；修改指标标题、注释和 `production-status.json` 输出，不访问本地 SQLite。
- [ ] **Step 4: 验证 GREEN** 重跑 `tests.test_site.TestLibrary.test_production_status_and_all_live_routes`。
- [ ] **Step 5: 回归** 运行 `scripts/.venv/bin/python -m unittest tests.test_site -v`，不得引入额外失败。

### Task 6: 完整验证、真实 canary 与全量恢复

**Files:**
- Create: `docs/pi-agent-restart-2026-12-04.md`
- Create at runtime (ignored): `scripts/state/bundle-v2/restart-*.log` 和现有 runner 正常产物

**Interfaces:**
- Consumes: Tasks 1–5、现有 `scripts.cli`、`controller_lock`、SQLite checkpoints 和 Git journal。
- Produces: 真实 canary 结果、全量控制器 PID/heartbeat，以及不夸大审核范围的报告。

- [ ] **Step 1: 安全前置检查** 确认旧 PID 已退出、`progress.finished=true`、无活动 mathnotes 容器、无 pending asset transaction；读取现有 pending Git outbox，只由 `Journal.prepare` 正常恢复，不手改。
- [ ] **Step 2: 安装既有可选依赖** 运行 `scripts/.venv/bin/python -m pip install -r .pi/skills/math-note-design/requirements-symbolic.txt`；确认 SymPy 1.14.0。
- [ ] **Step 3: 完整离线验证** 依次运行 catalog、Schema、scaffold、公式测试与 `--check`、scripts 46 项、Skill 测试、P0 audit、`tools/build_site.py`、根 tests 和 CI 中五个浏览器脚本。所有必须真实通过；否则停止，不启动模型。
- [ ] **Step 4: 选择 canary** 优先停止时退回 PENDING 且未耗尽预算的 `PRI-G02-S2-C07-001`；检查 checkpoint 后若已耗尽，则保留它并选一个普通 PENDING 主题。不得 reset/restart 清除预算。
- [ ] **Step 5: 运行真实 canary** 执行 `scripts/.venv/bin/python -m scripts.cli run --topic <selected> --sync --concurrency 1`，保存日志；预期六版真实生成、数学 Agent、Skill export、seal、promotion 和 runner 本地提交完成，状态 `VISUAL_SKIPPED`。
- [ ] **Step 6: 验证 canary** 执行 `verify --topic <selected>`、六份 publication/PNG 检查和隔离网站构建；必须为 MATCH。内容 BLOCKED、Git/runtime fatal 或 seal 不匹配均停止，不宣称 canary 成功。
- [ ] **Step 7: 全量后台恢复** 仅在 canary 通过后执行 `nohup scripts/.venv/bin/python -m scripts.cli run --all --sync --concurrency 2 > scripts/state/bundle-v2/restart-<timestamp>.log 2>&1 &`，记录 PID；随后确认 heartbeat FRESH、无 fatal、既有完成项复用且旧 BLOCKED 未被重置。
- [ ] **Step 8: 写真实报告** 记录代码测试、canary topic/状态、全量 PID/日志、启动时计数、视觉 NOT_RUN 和人工审核 pending；不得声称数学/视觉人工认证、Pages 容量已解决或线上已部署。
