# Math Notes 安全修复与生产重启设计

## 意图与已批准范围

用户选择方案 A：修复已确认的代码、安全和状态展示缺陷，保留“完整资产自动上线”和 `visual=skip` 的既有策略；验证后先用一个知识点做 canary，再恢复全量六版本生成。

## 目标

1. 构建必须拒绝文件头、清单尺寸和哈希看似有效但实际被截断或无法解码的 PNG。
2. `topic.schema.json` 与 `publication.schema.json` 都进入统一 CI 校验；构建发布资产前也执行 publication Schema。
3. Git 来源 URL 必须精确指向 `source.repo`、`source.commit` 和 `source.path` 对应的不可变 GitHub blob。
4. 恢复工作流不再在 `pull_request` 上以写权限执行 head 代码，也不再因自身 push 形成重复恢复；无资产变化应幂等成功。
5. 仪表盘明确区分“提交快照中仍未解决的 BLOCKED”和“实时本地队列”，保留原始快照数量及因六版齐全而移出的数量。
6. 保留现有 SQLite、检查点、seal、审计和 notes；用新代码先恢复一个 canary，成功后再以 `--all --sync` 恢复其余任务。

## 非目标与边界

- 不迁移 PNG/ZIP 到外部对象存储，不解决全量 Pages 容量问题；后续必须单独设计。
- 不改变自动上线策略，不把 `visual=skip` 改成 `agent` 或 `manual`，不把任何 publication 升级为 `published`。
- 不批量解除 BLOCKED、不重置 attempts、不删除 checkpoint、不伪造 seal 或审核证据。
- 不修改权威 topics 或既有笔记内容，不执行社媒发布、Git push、merge 或 PR 合并。
- 当前队列绑定生产 checkout 的 `main`；为遵守绑定与不在生产中切分支的约束，本次修复保留在工作树供用户审查，不手工改 Git 分支或队列绑定。生产运行器只提交其白名单内的审计与新笔记。

## 方案比较

- **A（已选）**：修复明确缺陷，保留上线与视觉策略，canary 后全量恢复。最快恢复生产，但 Pages 容量和人工视觉缺失仍是已知风险。
- **B**：同时要求人工发布门禁和视觉审核。质量更高，但现有作品都不能视为人工通过，且不适合快速全量恢复。
- **C**：同时迁移外部资产存储。能解决长期容量问题，但需要独立架构、凭据和迁移工作，不属于本次快速修复。

## 实施设计

1. **测试先行**：为损坏但重签哈希的 PNG、无效 draft/published publication、可变 GitHub URL、危险 PR 触发器和含混 BLOCKED 文案分别建立失败回归。
2. **最小实现**：在 `tools/build_site.py` 完整解码 PNG；在 `tools/validate_schema.py` 提供可复用 publication 校验；在 `tools/catalog.py` 精确构造并比较 blob URL；收紧 `.github/workflows/recover-primary-topics.yml`；扩充 `production_status` 的快照计数和页面说明。
3. **环境验证**：安装现有 `requirements-symbolic.txt`，运行 catalog/schema/scaffold、公式、Skill、runner、全库构建、单元测试和浏览器烟测。不得把先前缺少 SymPy 的环境失败当作代码通过。
4. **生产前对账**：确认旧控制器已 `finished=true`、无活动容器、无 pending Git/asset transaction；记录停止时状态。所有变更后的 fingerprint 通过现有显式 `--sync` 流程处理。
5. **Canary**：用 `scripts/.venv/bin/python -m scripts.cli run --topic <selected-topic> --sync --concurrency 1` 恢复一个未耗尽主题。必须实际完成六版渲染、seal、promotion 和 runner 提交；内容 BLOCKED 不得改判成功。
6. **全量恢复**：canary 和 `verify --topic` 通过后，以 `--all --sync --concurrency 2` 后台启动，记录 PID、日志和首轮 heartbeat/status。既有完成项必须复用，既有 BLOCKED 必须保留。
7. **证据**：新增实际重启报告，区分代码测试、真实模型调用、资产完整性、视觉 NOT_RUN 和人工审核 pending。

## 留给实施者的决定

- 根据停止后的 checkpoint 选择一个未耗尽 canary；若候选自身数学内容阻塞，保留阻塞并另选一个普通 PENDING 主题验证基础设施，不降低门禁。
- 在不扩大范围的前提下选择最小测试辅助函数；不得为通过测试而削弱 Schema 或资产检查。
