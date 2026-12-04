# Pi 生产运行审查 · 2026-12-04

本次基于生产 checkout 合并提交 `08c710c`、本地 SQLite/检查点/usage、实际进程和 seal 文件检查。代码修复在独立工作树、从 `origin/main` 的 `1954943` 开始；不携带本地生产提交。下列生产数字是 **16:29 上海时间的本地快照**，不是 GitHub 实时状态，也不是逐张数学/视觉认证。未运行新模型调用，未编辑权威目录、既有笔记、Skill 双镜像、生产 SQLite 或 seal。

## 当前状态与进度

- 生产控制器 PID 47903，启动于 12:15，冻结状态 T；两个相同 checkout 标签的 Docker worker 为 Paused。冻结前仍持续产出提交，并非已崩溃。用户的暂停要求继续有效。
- 1138 个队列项：25 VISUAL_SKIPPED、47 BLOCKED、2 GENERATING、1064 PENDING。两项进行中为 PRI-G03-S1-C06-001 / 002，不能把数据库阶段解释为当前正在执行。
- 合并后的本地 notes 有 55 个知识点、330 个 publication，全部 reviewing、math/visual pending；目录存在与独立审核通过要分开。当前生产完成主题覆盖约 4.83%，编辑 published 为 0。
- 生产 checkout 的 catalog 与实际站点构建均通过：330 个有效版本、1998 张 PNG，55 个六版完整主题。构建检查是资产完整性验证，不是逐张视觉或数学复核。
- 30 个 BLOCKED 来自历史资产保护，17 个来自修复预算耗尽；不能把 47 全部视作模型生成失败，也不能因其已有 PNG 就自动改成完成。
- 本轮 started_at=2026-12-04T04:15:43.419032+00:00 后登记 419 次调用：239 generate、180 review_math；410 completed、5 error、4 failed_length。completed 仅表示调用返回，包含随后校验不通过的候选。历史累计为 682 次，两个口径不能混用。
- 本轮 provider 报告 input=21472119、output=5320903、reasoning=4910612、totalTokens=26793022；存在缺失 usage，无法据此推断账单，reasoning 不再次加到 totalTokens。

证据：生产 `scripts/state/bundle-v2/jobs.sqlite3`、`progress.json`、`usage-events.jsonl`，以及 `work/<topic>/<fingerprint>/checkpoint.json` 和 seal；本地状态按原规则忽略提交。快照用 SQLite mode=ro 读取，不运行 sync/retry 或改写状态。进程通过 ps 和带 checkout 标签的 docker ps 核实。

## 资产与队列的真实差异

25 个完成项：19 个原 seal 与当前六槽完全匹配；6 个不匹配，恰对应本次拉入远端的修订主题：

- PRI-G02-S2-C06-002
- PRI-G03-S1-C02-001、003
- PRI-G03-S1-C03-001
- PRI-G03-S1-C04-001、002

这说明版本发生变化，不足以判定资产损坏；正常 sync 会保护性阻塞这些主题，不应回滚远端修订或用现状伪造 seal。

30 个历史资产保护项中，21 个当前 row 指向的原 seal 不匹配，9 个缺少该 row 对应的原 seal。这里只核对原 row 的 seal，不声称已查遍所有历史归档。缺失项为 PRI-G01-S1-C01-002/005、PRI-G01-S1-C04-001、PRI-G01-S1-C05-002、PRI-G01-S2-C03-001/002/003、PRI-G01-S2-C04-001/002。已完成文件须走 inspect-existing、可复现核验、独立审核与显式 adoption/revision 流程，不能批量重生覆盖。

## 阻塞分析与处理顺序

17 个耗尽项的最终反馈：math 9、communication 3、双语结构/数字一致性 3、render 1、schema 1。它们使用旧运行器；不能把这次观察当作新诊断/收敛实现已获实测证明。

1. **P0 数学条件先处理。** PRI-G02-S2-C06-001 英文总结无条件声称对角折叠不重合，与同课正方形内容冲突。保留阻塞，在特定长方形条件下修正双语论断后重新独立复核。预算增加不能修正结论。
2. **教学范围不能被简短模板掩盖。** PRI-G03-S1-C02-002 要求竖式和进位，但候选主要为横式，且未解释最后一次进位；图形能力不足时应该 BLOCKED/维护渲染能力，不能把换标题视作解决。其余 math 项涉及长度概念、图中不可见标签、倍数语义、角的方向条件等；逐条用 final feedback + source description 验证，而非只修 JSON。
3. **诊断到修复要收敛。** 远端已新增双语诊断、DOM 预检、配对语义 patch、收敛历史和显式预算恢复。先在已检查的历史候选及跨学段少量样本上验证；不得 blanket retry 17 项或清空旧状态。
4. **视觉与出版继续独立。** 默认 visual=skip，真实 Chromium/PNG 审计不等于视觉审核，全部 publication pending 保持诚实。模型数学审查属于独立会话，但与生成使用同一模型，不是跨模型或人工数学认证。
5. **恢复前解决本地生命周期漂移。** 先区分 19 个匹配完成项、6 个远端修订项、30 个历史资产保护项、17 个内容阻塞项、2 个冻结中的调用，再决定各自 recovery/adoption 路径。历史快照不能当成当前队列权威。
6. **网站阻塞数不是实时队列。** 当前已提交 `production-blocked.json` 只记两项历史阻塞，因其现已有六版资产，构建显示 blocked_topics=0；本地实际仍有47个 BLOCKED。这是快照与队列口径差异。旧控制器正式收尾后应按既有 export_blocked 流程审查更新，不能把网页0当作没有生产问题。

## 本次修复

- 原 SIGTERM 仅停止领取下一个 topic，当前 topic 仍可继续多轮修复调用。新增 RunInterrupted 和共享 stop event，模型调用入口与工作流持久边界配合；当前调用审计完成后保留候选/数学缓存，再返回 PENDING，不新起模型调用。封存和 promotion 不在中途打断。
- 行政停止不再消耗领取 attempts；基础设施重试等待可唤醒，fatal 同时触发全局停止。
- 进度监控使用独立停止事件，等待在途调用时仍刷新 stop_requested 与心跳。status 增加 FRESH/STALE/UNKNOWN/FINISHED；冻结但队列不变也提示过期。
- status 改用 SQLite 只读连接，不创建假空队列或执行 schema/WAL 设置。
- calls 保留兼容的跨轮累计口径，新增 run_calls，避免把前次尝试误记成本轮消耗。

所有改动均是新控制器行为，**不会热更新被冻结的旧控制器**。没有自动取消旧容器、恢复进程、重试任务、接纳资产、续跑全量或升级出版状态。

## 验证与后续上线边界

新增回归覆盖停止后的真实调用审计、候选和数学缓存恢复、领取次数保留、停止标志、冻结心跳、无效/超前时钟、只读连接与分轮 usage。使用 fixture 模型与 renderer，不把模拟测试称为真实 API 测试。

实际验证结果：修复分支46项 scripts 测试、61项仓库测试通过；catalog、build_site 通过，桌面/手机浏览器烟测通过（本地 HTTP 服务器打印了客户端断连的 BrokenPipeError，烟测断言与退出码仍通过）。修复分支以远端为基线，因此构建52个主题/312个版本；生产 checkout 另行只运行 catalog/build_site 验证55个主题/330个版本。不提交 `_site`、浏览器截图、ZIP、缓存或本地运行状态。

代码合入后仍需在原 checkout 收尾旧控制器/在途容器，检查 Git pending/outbox，再根据新指纹显式迁移 unsealed 检查点；不复制审核/渲染缓存来绕过新门禁。六个远端修订项必须保留新资产并核验修订证据；缺 seal 的历史项不伪造 provenance。完成这些维护后才适合另行恢复选定主题生产。此次保持暂停。
