# 逐篇修订管线升级（2026-12-25）

范围：`tools/pi_repair.py`、`tools/repair_queue.py`（新增）、`tools/repair_supervisor.py`（新增）、
`tools/repair_status.py`、`tools/repair_background.sh`、`.pi/skills/math-note-repair/`、
`tests/test_pi_repair.py`、`tests/test_repair_queue.py`。渲染器（`math-note-design`）与任何
`notes/**` 成品均未改动，因此既有 6,426 份导出的有效性不受影响，无需重排队。

## 1. 历史结果对账（2026-12-21 队列快照）

以 `~/.local/share/math-notes-repair/progress/*.json` 与本地 Git 为准，而非此前的口头汇报：

| 项 | 实测 | 说明 |
| --- | ---: | --- |
| 队列快照 | 1,071 个知识点 | `docs/note-audit-2026-12-21/queue.jsonl`，覆盖 `notes/` 全部 6,426 份 `content.json` |
| 已提交（旧称 `pushed`） | 691 | 其中 369 已推送到 origin，**322 个仅本地提交**（12-23 17:22 起取消 push） |
| `partial` | 228 | 候选通过导出但复核有异议或部分字段被撤回 |
| `blocked` | 98 | 图形/版式 54、阅读稿独有页码/内容 22、其他 15、数学条件/题目缺陷 7 |
| `unchanged` | 54 | 独立复核确认无需改动 |
| 未处理 | 0 | 第一轮全覆盖；`errors.jsonl` 82 条，81 条为 `expected clean main`（git 锁事故） |
| 模型调用 | ≈2,347 | `production.log` 中 `editing` 1,340 + `checking` 1,007 |
| 状态目录 | 8.8 GB | `checkout/` 5.2 G、699 个临时工作目录、`pilot*` 79 M、`venv` 215 M |
| 出版状态 | 全部 `reviewing` | `review.visual = NOT_RUN`，机器结果不等于人工验收 |

结论：旧管线把 326 个知识点留在 `needs_review`；历史 `pushed` 一词与“已锁定本地提交”语义不符；
`partial`/`blocked` 没有再次进入调度；失败与租约无持久记录。

## 2. 持久队列（`tools/repair_queue.py`）

SQLite（WAL）`~/.local/share/math-notes-repair/queue.db`：

- `topics`：`topic` 主键（**去重**），`tier`、`priority`、`state`、`rounds`、`max_campaign`、`attempts`、
  `lease_owner`、`lease_until`、`heartbeat`、`commit_sha`、`reason`、`evidence`、`issues`、`updated`。
- `variants`：每个知识点六行（`zh-CN|en × xiaohongshu|douyin|wechat`），记录 `state`/`fingerprint`。
- `ledger`：只追加的执行台账（claim / release / hold / lease-reclaimed / visual-evidence / round / seed）。
- `meta`：`campaign` 轮次。

优先级（tier 越小越先）：`1 math-defect`（P0 纠错 ID、`evidence.teaching` 人工提示、快照中
`plain_scripts` 的裸 LaTeX 缺陷）→ `2 previously-blocked` → `3 previously-partial|error` →
`4 refinement`（历史已提交，需质量精修）→ `5 verification`（历史 `unchanged`，需再验证）。

语义要点：

- **领取**：`BEGIN IMMEDIATE` + 单条 `UPDATE`，条件为 `state ∈ 可领取集合 AND rounds < campaign AND
  rounds < max_campaign AND attempts < campaign*3 AND lease_until <= now AND next_eligible <= now`，
  排序 `tier, priority, updated`。同一 topic 永不同时被两个 worker 持有。
- **租约**：30 分钟，心跳线程每 30 秒续期；只有持有者能续期。过期由 `reclaim()` 释放并计一次尝试，
  累计到 `campaign*3` 次后记为 `error`（不再无限重试）。
- **轮次**：`requeue --tiers 1 2` 打开新一轮（`campaign+1`，并只提升选中档位的 `max_campaign`），
  因此“全库第一轮”与“定向精修轮”互不污染，重复调用 `requeue` 不会重复排队（主键去重）。
- **优雅停机**：`STOP` 置位后当前题收尾，未领取的任务保持可领取；`hold()` 不消耗轮次。
- **只读**：`readonly()` 用 `mode=ro` 打开，面板与 `status` 不会建库或迁移。
- **迁移**：`seed()` 把历史 `progress/*.json` 映射为 `committed|unchanged|partial|blocked`，
  保留 `commit` SHA 与 `reason/math/verification/discarded/prior_concerns/error` 到 `evidence`，
  `pushed` 归一为 `committed`（`pi_repair.normalize`），历史证据不丢。

## 3. 控制器（`tools/pi_repair.py`）

- **恰好两个 topic worker**：每个 worker 一次只领一题，走完 诊断 → 编辑 → 复核 → 验证 → 导出 →
  提交确认 → 存证 → 释放，再领下一题。
- **唯一串行 Git 协调者**：`ThreadPoolExecutor(max_workers=1)` 只做 `publish()`；worker 等待结果。
  `publish()` 校验“干净 main + 暂存指纹 + 只含本题路径 + 暂存差异全在本题目录”，
  提交失败 `git reset --hard base` + `git clean -fd -- <path>` 回滚（修复历史上 42 个残留暂存文件的事故），
  git 锁冲突按 1.5,3,6,12,20 秒重试。
- **不推送**：删除了 `push()`、远端确认与 `--push` 参数；`run --push` 现在直接是用法错误。
  `git push` 不再出现在任何执行路径，断网也能运行。本地提交用 `pending.json` journal 对账
  （跨控制器提交、单条旧格式 journal、被中断的提交都能复原）。
- **启动恢复**：`recover()` 先对账 journal 再回收过期租约，孤儿租约回到可领取状态并写台账。
- **失败隔离**：单题异常写 `errors.jsonl`（脱敏、截断）并继续；只有“Pi 不可用 / 停止中 / 磁盘不足 /
  鉴权失败”才暂停控制器。
- **崩溃恢复**：worker 线程随进程消失，租约到期即被下一轮 `recover()` 回收；`attempts` 有上界。

## 4. 修订能力扩展：结构化整页重写

文字白名单（`changes`）不足以修复图形/版式/公式/区块结构问题，这是历史 98 个 `blocked` 的主因。
新增 `pages` 通道：模型可给出 `{"zh-CN.4": {整张卡片对象}}`，字段必须属于渲染器已支持的卡片 schema
（`layout/theme/title/eyebrow/lead/formula/figure/figure_spec/figure_scene/math_checks/symbolic_claim/
storyboard/caption/blocks/takeaway/purpose/cue/question_id/answer_to`），未知字段、越界页码、
`title|layout` 缺失、payload > 8KB、无实际变化一律拒绝。

校验链（全部由控制器执行，模型不可绕过）：

1. `filter_pages()`：改写页必须与另一语言对应页 `structural()` 全等（版式、图形、purpose、区块结构与
   数字/运算符序列）；不一致的页撤回并记 `discarded`，全部撤回则拒绝。
2. `candidate()`：`build.py`（schema + MathML 白名单 + `english_leaks`）、`communication.py review()`、
   Chromium 实测、六版 `export.py` 真 PNG、manifest 卡数、ZIP 逐字节。
3. 独立复核会话（`second_opinion`）重新解题并核对阅读稿独有条件。
4. `validate_ready()` 与提交前指纹校验。

`blocked` 仍然保留：需要新图形（渲染器没有的预设）或改题时，模型必须报告阻塞而不是硬改。

## 5. 浏览器检查与视觉证据

- 新增 `probe()`（`PROBE_JS`）：卡片截断、缺失图片、MathML 未渲染、区块越过编辑框、区块互相重叠、
  图形子元素横向越界、文字对比度 < 3:1 警告。仅纳入硬门的是 error 级；对比度为警告。
  抽样 270 份版本误报 1 份（`PRI-G06-S2-C02-001` 英文小红书第 1 页 takeaway 越界）。
- 新增 `capture()`：六版各一张手机宽度（380 px）整页 JPEG，存
  `~/.local/share/math-notes-repair/evidence/<ID>/{before,after}/`，提交前后各一组；
  面板 `/topic/<ID>` 直接查看。保存上限 `EVIDENCE_KEEP = 400` 个最新知识点，超出按 mtime 清理旧图，
  文本证据永久保存在 `ledger`/`evidence` 里。
- **视觉验收 = NOT_RUN**：当前 provider 不支持图片输入（`scripts/README` 已声明 `visual=skip`），
  因此不调用视觉模型，也绝不把 DOM 测量或截图生成说成视觉通过。每篇写入 `visual_review: NOT_RUN`。

## 6. Skill 与共享规则

`.pi/skills/math-note-repair/`：`SKILL.md` 重写（受控 CLI 表 + 领取/定位/编辑/交付），
新增 7 份 references：`math-correctness`、`pedagogy`、`editorial-design`、`anti-ai-slop`、`diagrams`、
`bilingual`、`visual-acceptance`。控制器 prompt 中重复的规则改为引用这些参考，并加入
“像正式出版教材、不堆装饰、收益不明确时不做改动”的编辑标准。
`prompt()` 仍以 `SKILL.md` 的 `## 领取任务` 之前部分作为前言，接口不变。

## 7. 测试

- `tests/test_repair_queue.py`（新增 17 项）：幂等去重、六版本行、优先级与档位映射、
  并发领取互斥、租约独占/心跳/过期回收、崩溃重试有界、重放证据、优雅停机、
  新一轮作用域、只读连接、台账只追加、`pages` 白名单与双语门、`--push` 移除、
  两 worker 并发 + 提交串行 + 无重复领取、单题异常不影响其他题、STOP 后无残留租约。
- `tests/test_pi_repair.py`（28 项，含新增 `committed` 语义与历史 `pushed` 迁移用例）。

## 8. 试点与回归（2026-12-25，真实 Pi 调用）

真实调用 `iagent/standard` + thinking high，`--attempts 1`，隔离试跑目录
`~/.local/share/math-notes-repair/pilot-*/`（不写正文、不提交）。样本覆盖档位 1/2/3/4/5。

### 8.1 第一批：8 题（旧 prompt，无 `page_schema`）

| 知识点 | 档位 | 历史状态 | 本次结果 | 说明 |
| --- | ---: | --- | --- | --- |
| SEN-G12-S1-C15-007 | 1 | blocked | blocked | 轴截面图 SVG 与图注在六版溢出，模型判断文本无法修 |
| ALE-S2-C05-02 | 1 | blocked | blocked | 复核提出数值/条件异议（`review:`） |
| ALE-S1-C05-03 | 2 | blocked | blocked | 第 2 页 normal-symmetric 图溢出 |
| EXT-EXP-odd-squares | 2 | blocked | **ready** | 缩短英文第 2 页标题/导语/图注后通过全部校验（历史阻塞项首次可修） |
| ALE-S2-C04-06 | 1 | blocked | blocked | 候选仍触发 `block child overflow`，按页撤回后无剩余改动 |
| JUN-G06-S2-C08-003 | 3 | partial | partial | 候选通过导出，但复核仍有异议字段被撤回 |
| ALE-P1-C05-04 | 4 | committed | partial | 同上，撤回 4 个字段 |
| ALE-P1-C01-08 | 5 | unchanged | **ready** | 发现第 7 页“重根不是端点”的真实数学表述缺陷并改写 |

8 题：ready 2 · partial 2 · blocked 4。历史 10 题基准（1 次尝试批次）为 ready 3 · partial 1 · blocked 4
（口径不同：本次含 2 个历史 blocked、1 个 partial，旧样本多为阅读稿版式类）。

### 8.2 第二批：3 个图形/版式阻塞题（加入 `page_schema` 与 pages 升级规则）

| 知识点 | 结果 | 备注 |
| --- | --- | --- |
| SEN-G12-S1-C15-007 | blocked | 已产出 `pages: ["zh-CN.3","en.3"]`（derivation→visual），但英文页仍越界，被版式门拒绝 |
| ALE-S1-C05-03 | blocked | 已产出 `pages: ["zh-CN.2","en.2"]`（concept→visual + 缩短图注），英文页仍溢出 |
| JUN-G09-S1-C25-004 | partial | 第 3 页导语被撤回（数字/排版门），第 1 页 takeaway 通过 |

结论：结构化重写通道确实被使用并被门禁严格执行（撤回→`blocked`/`partial`），但**渲染器本身的版面容量**
是这 3 题的真正瓶颈；这属于 Skill 渲染器变更，会令既有导出失效，按仓库约束不在本次改动范围。

### 8.3 端到端提交与背景运行

- 提交链路验证：`EXT-EXP-odd-squares` 的隔离候选被移入生产暂存布局后经 `publish()` 校验并提交
  `2983bdee7f`（仅该知识点路径、review.md 追加改动/演算/独立复核/NOT_RUN、PNG 重新导出）。
- 控制器空跑：`run --limit 2`、`run --limit 2 --topics ...` 各验证一轮，租约全部释放、无残留 `claimed`。
- 背景运行：`tools/repair_background.sh start` 后 6 分钟内处理 16 个知识点，
  产出本地提交（`ALE-S1-C03-03`（历史 blocked）、`EXT-EXP-monty-hall`、`JUN-G07-S1-C10-005` 等），
  两 worker 并发、提交串行（`ledger` 中 `claim`/`release` 交错，`publish` 一次一个）。
- 并发人工提交保护：`publish()` 发现工作区脏时抛可延迟错误，`work()` 用 `hold` 归还租约
  （不消耗轮次）并在 5 秒后重试，不会把题目误判为 `error`。
- 监督：`stop` 后 50 秒内控制器与 supervisor 干净退出，`leased = 0`。
- 控制器输出写入 `$S/production.log`（历史记录保留），supervisor 自身事件写入 `$S/supervisor.log`。

### 8.4 全库测试

`python -m unittest discover -s tests`：140 项，`test_pi_repair` 28 项与 `test_repair_queue` 18 项全部通过。
存在 1 项失败（`test_gitignore_contract` 要求 `.sh` 后缀护栏）与 13 项 `test_video_pipeline` 错误，
在 `git stash` 干净基线上同样复现，属既有问题，与本次改动无关。

## 9. 运行与恢复

```bash
tools/repair_background.sh start     # 由 supervisor 托管控制器（main 分支、独立锁）
tools/repair_background.sh monitor   # 只读面板 http://127.0.0.1:8001/
tools/repair_background.sh status    # 队列统计 + screen 会话
tools/repair_background.sh stop      # 置 STOP，当前题收尾后退出
tools/repair_background.sh resume    # 清除 STOP 并重新托管
$HOME/.local/share/math-notes-repair/venv/bin/python tools/pi_repair.py requeue --tiers 1 2 3
```

- supervisor（`tools/repair_supervisor.py`）独占 `supervisor.lock`；控制器独占 `controller.lock`，
  重复启动返回 2 并记 `duplicate-supervisor`。退出码非 0 时按 15→30→60…（上限 300 秒）重启，
  10 分钟内超过 5 次判为 `restart-storm` 并停手（退出码 3），需人工查看日志后 `resume`。
- 只有队列耗尽（`run` 返回 0）或 `STOP` 才正常结束。
- 全部执行只产生**本地提交**：不为 push 做任何校验，也不依赖 GitHub 连通性。

## 10. 监督与自动恢复（2026-12-26 增补）

第一轮跑完（19:17→02:44，615 个本地提交）后暴露并修复的问题：

| 问题 | 修复 |
| --- | --- |
| `requeue --tiers 3` 按**历史档位**选题目，把已在上一轮 `committed` 的题重新领取并可能降级 | `next_round(..., states=...)` 按**当前状态**选择；`requeue --states partial` 才是精修轮 |
| 两个 worker 任一致命错误（鉴权/Pi 不可用/磁盘）只让该线程死亡，控制器仍退出 0，supervisor 会误判为“跑完” | `run()` 收集线程异常并重新抛出 → 控制器非 0 退出 → supervisor 退避重启，且不消耗轮次 |
| 基线阻塞题（`prepare` 早期 ValueError）只有 `error` 字段，队列 `reason` 为空、面板看不到原因 | `summarize()` 生成原因（reason / error / 撤回字段 / 历史异议），并回填 284 条历史记录 |
| 租约 30 分钟 < 单题最长耗时（3 次 × 900 秒 + 开销） | 租约改为 60 分钟 + 30 秒心跳 |
| supervisor 只按退出码处理，控制器卡死（无输出）无法发现 | supervisor 轮询 `production.log` 增长，静默 >20 分钟 → `stalled-controller` 终止并重启 |
| 无人值守时无法判断健康、也无法自愈（重启/注销后） | 新增 `tools/repair_watchdog.py`（screen `math-notes-watchdog`）：每 5 分钟 `health()`，有排队但无 supervisor/controller 时自动拉起，每小时最多 4 次，`STOP` 或队列耗尽即停 |
| `pi_repair.py ledger 12` 这种位置参数报错 | 接受位置计数 `ledger 12` |

健康检查（`tools/repair_background.sh health`，退出码 1 表示不健康）：20 分钟无队列事件却仍有租约、
15 分钟无心跳的租约、可用磁盘 <10 GB、最近 1 小时错误 >20 条、supervisor/controller 是否存活。

## 11. 已知限制

- 326 个历史 `needs_review` 需要独立轮次与人工复核；`blocked` 中需要新图形的仍会保持 `blocked`。
- `partial` 按设计不自动提交（复核有异议或字段被撤回）。
- 视觉验收仍是人工事项；本目录没有视觉模型能力。
- 面板与 `status` 只读队列与截图，不重建站点；`_site` 需另行 `python tools/build_site.py`。
