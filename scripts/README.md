# Pi Agent Loop · 一知识点六版本自动生产（v2）

## 安全停止与运行健康

收到 SIGINT/SIGTERM 后，新控制器停止领取任务；当前模型调用完成后先保存 usage 与 Git 审计，再在候选/审核/渲染边界停止，不进入下一次模型调用。已开始的六槽 seal/promotion/最终提交完整收尾。未封存任务回到 PENDING，保留检查点、候选、缓存及修复轮数，并退还这次领取的 attempts；暂停不等于内容失败。基础设施重试等待可被停止信号唤醒。当前 API 调用仍可能等待至 timeout，不承诺立即撤销服务端请求。

停止请求会记录 `stop_requested=true`，等待当前调用收尾时心跳继续更新。`status` 使用 SQLite 只读连接，不创建队列或迁移 schema；缺少队列会明确报错。心跳超过 15 秒、时钟明显超前或时间戳无效时显示 stale/unknown，不能把不变的 GENERATING 阶段当作仍存活的证明；过期不等同进程死亡，SIGSTOP 也会冻结心跳。结束报告显示 FINISHED。`calls` 保留选定 topic 的历史累计口径，`run_calls` 才是 started_at 之后已登记的调用/usage；provider 缺失的 usage 不估算，reasoning 不与 output 再次相加。

这些语义只适用于新启动的代码。SIGSTOP/Docker pause 是现场冻结，不能加载修复，也不会重置模型超时。旧控制器、旧检查点和人工/远端修订后的资产需先按生命周期流程对账；不要直接 SIGCONT 后批量生产。维护不自动续跑全量任务。实际本地审查及未解决事项见 [运行审查](../docs/pi-agent-health-2026-12-04.md)。

**任务单位是 topic_id，不是语言或平台。** 使用仓库实际 `.pi/skills/math-note-design/SKILL.md`。当前 main 规划 **1138 个知识点 / 6828 个版本**；实际数量以 catalog 为准。每次一个独立 Pi Generator 会话返回 `{"zh-CN": deck, "en": deck}`；两个 deck 使用同一教学设计和相同数学内容。Python 根据语言和 platform 字段确定性派生六个版本。所有平台使用原 Skill profiles 注脚，不额外编造内容、主题或页脚。网站仍可保留默认中文/小红书。本次获得授权的全量批次继续使用六版本工作流，不拆分为单平台独立创作。

## 安装及预检（Linux/macOS/WSL；Python 3.11+、Docker、Chromium）

```bash
python -m venv scripts/.venv   # 2026-12-29 已清理；需要时按此重建，或用 ~/.local/share/math-notes-repair/venv/bin/python
source scripts/.venv/bin/activate
pip install -r scripts/requirements.txt
pip install -r .pi/skills/math-note-design/requirements.txt
python -m playwright install chromium
docker build -t math-notes-pi:local -f scripts/Dockerfile scripts
# 已验证默认包版本：@earendil-works/pi-coding-agent@1.5.2
# 如使用其他版本，必须用 --build-arg PI_PACKAGE=包名@确切版本 重新验证
python -m scripts.cli doctor
python -m scripts.cli probe
python -m unittest discover -s scripts/tests -v
```

Dockerfile 默认固定 Pi 1.5.2。`scripts/.dockerignore` 排除 `state/`、`audit/`、`.venv/`、缓存和 `local.json`，避免把本地日志、审计或凭据上下文送进 build context。doctor 只做离线本地检查：已构建镜像、实际 CLI flags、模型注册、catalog/views/六槽位和 Chromium；它**不调用模型**，因此不能证明 provider 实际支持 high 或图像。doctor 使用 `STATE` 下的临时目录（Colima/Docker Desktop 需要共享该 `/Users` 路径），并只输出经过脱敏的 Docker/mount 诊断，不打印 registry 或凭据。`probe` 使用同一 Pi 容器、同一脱敏 registry 和真实凭据发出一次最小请求，要求严格 JSON `{"ok":true,"answer":2}`，核验模型 identity，并写入正常的安全审计事件；它不是生成或视觉能力证明。首次运行会锁定当前镜像 ID，并记录镜像、Pi 版本和模型配置摘要；同一任务不能混用不同运行器。Pi 独立容器明确加载指定 Skill，另外把真实 SKILL.md、references、content schema、profiles、AGENTS.md、单条 topic 及关联前置标题作为附件传入。模型工具完全关闭；没有完整仓库、其他 notes/data、Git 凭据或宿主 Shell 挂载。使用受信任的 Docker 镜像，默认 bridge 不是严格 API-only 出口白名单；生产可设置已限制出口的专用 Docker network。禁止 host/container 网络。不要挂载 Docker socket。

默认模型配置 `~/.pi/agent/models.json`，也可传 `--models /path/to/models.json`（子命令之前）。`model` 配置是 **provider/model_id**，只按第一个 `/` 分割，model_id 可继续包含 `/`；本机真实 registry 是 provider `iagent`、model id `iagent/standard`，因此配置为 `iagent/iagent/standard`。运行器只在 models.json 中查找并传入该 provider 下的该一个 model，要求 `reasoning:true`；`visual=agent` 时还要求 `input` 含 `image`。apiKey 只接受 `credential_env` 批准变量的裸 `NAME`、`$NAME` 或 `${NAME}`，统一规范化为 Pi 1.5.2 实际解析的 `${NAME}`；拒绝明文密钥、任意命令或其他变量。默认批准 `IAUTO_API_KEY`。`max_output_tokens`（默认 32768，校验范围 1024–262144 且不得超过 contextWindow）覆盖该 model 的 `maxTokens`，不改变声明的 `contextWindow`（本机 512000）。当前标准模型声明文本能力，故默认 `visual=skip`；需要视觉 Agent 时显式改成 `visual=agent` 并确认 registry 支持图片。只提取该 provider 的该 model，不挂载 `~/.pi` 或其他 provider。若 iagent 依赖自定义 extension 或主机 localhost，请先提供容器可达且兼容 models.json 的 endpoint；不提供宿主无隔离回退。模型配置中的其他 headers 等仍由用户自己管理，不应加入多余凭据。

## 使用

```bash
python -m scripts.cli plan --all --dry-run
python -m scripts.cli run --topic PRI-G01-S1-C01-001
python -m scripts.cli run --all --limit 10 --concurrency 2
python -m scripts.cli run --all --concurrency 2 --resume
python -m scripts.cli run --all --concurrency 2 --sync
python -m scripts.cli status
python -m scripts.cli inspect --topic PRI-G01-S1-C01-001
python -m scripts.cli verify --all
```

`--limit` 是知识点数（10 = 60 个版本）。`--stage` 可选择 primary/junior/senior/cross-level。已删除独立语言/平台选择：一个任务必须做齐六版本。默认全局双并发，`--concurrency` 支持 1–4（最多四个正在工作的 Pi 容器），一个 controller；每个 Worker 依次处理一个 topic，Generator、Reviewer、Fixer 使用独立 Pi 进程。已完成任务不重复执行，resume 自动恢复。计划仅使用 catalog 的权威 JSONL，路径从 note_dir/language_slot/variant_id 计算。先修顺序为调度偏好，不是全部先修完成的强制屏障；不推断候选依赖。

macOS 长任务可用 `caffeinate -i -s -w <controller-pid>` 在控制器存续期间防止空闲休眠；`-s` 的完整系统防休眠以接电为条件。手动睡眠、合盖导致的强制睡眠、断电或 Docker/网络不可用仍会中断实际计算，恢复后须由 checkpoint 续跑。

`run --sync` 是显式的全目录对账：**只有指纹真正改变且旧/当前六槽位均为空** 的未完成 job/checkpoint 才会归档旧 metadata 并重新排队；同指纹 job 的 status、attempts 和检查点原样保留，重复 sync 幂等，不会产生新 archive 或重置尝试次数。仅中断的 active status 由 `db.recover` 恢复；同指纹的已封存部分 PROMOTING 会进入 `execute` 的正常 seal 恢复路径，不会误判为未知资产。不会删除审计或旧日志。已完成 topic 只有在其实际六槽位与旧 seal 完全匹配时才复用并跳过，绝不会重新生成或覆盖；旧 seal 不匹配则安全 BLOCKED。普通 `run`（不带 `--sync`）也验证已完成 seal 并保护未知资产，但拒绝指纹改变的未完成任务，必须显式 sync。若已完成 topic 的 catalog source row 已变化，会在 `STATE/sync/source-changed/` 单独标记，不静默覆盖。没有已知 seal 的任意已有 notes 一律作为 protected BLOCKED，不覆盖。不会 blanket reset 已完成 job。实际复用数以本地 seal 与当前 catalog 对账为准，不写死历史计数。

`status` 读取 durable `STATE/progress.json` 并用独立 SQLite 连接比较当前队列；若进度文件落后于实际 status/phase/errors，会明确输出 `stale: true` 和 live 快照，不静默展示旧运行。它不调用 Git。运行期间由独立连接、固定小间隔的进度监控线程更新 `STATE/progress.json`（完成/信号时停止并 join），不在模型调用期间保持整段 RUNNING。运行报告另写 `STATE/run-report.json`，记录 selected/reused、状态计数、active topics、安全错误摘要、时间戳、drained/finished 和已知的调用次数/usage；不记录 thinking、raw JSONL、prompt 或凭据。达到终态的 BLOCKED topic 不影响其他无关 topic 继续处理，但认证/权限（401/403）或 Git runtime 致命错误会停止 controller 领取新任务。退出码和报告都不会在仍有 BLOCKED/FAILED 时声称全部成功。

## 整体门禁

1. Generator 同一次响应生成双语 bundle，共用主题、卡片数、顺序、布局、purpose、图形、block 结构、tone、role、question_id/answer_to 和数学表达。允许本地化文字及 MathML mtext，显式数字在对应字段保持相同；例如中文“一年级”对应英文 “Grade One”，不要写成 “Grade1” 而多出一个数字 token。
2. bundle.py 逐项检查结构和 MathML 树，严格相同语言平台只改 platform。结构不一致时返回有界 JSON Pointer 诊断，含 expected/actual 值或数字 token 列表；不放松数学、数字、图形或结构相等性。先用 Skill communication.py 检查两套源 deck 的教学结构，尚不渲染。现有 Skill 可能对中英文应用不同字体/换行；目标是同一视觉系统，而不是不同语言像素完全相同。若排版溢出，修复双语 bundle，不私自改 renderer。
3. 独立数学 Agent 在六版渲染之前同时审核双语语义、例题/答案/定义域/边界/图形/来源，覆盖所有卡片；未通过则先修复，禁止渲染该候选。通过后 Python 派生六版，使用 Skill communication.py/build.py/export.py 真正导出 PNG；另比较同语言三平台 HTML（除 footer 与 data-platform 标识外必须一致）。独立视觉 Agent（仅 `visual=agent`）对六版本每页实际 PNG + 360px 缩略图审核，每次核验 edition/page。首个版本的每页审核附加真实六版同页缩略图矩阵，要求跨版本视觉一致性确认（不额外启动 Agent）；全量视觉成本较高；缓存按输入和图片哈希复用。人工终审仍必要。默认 `visual=skip`：不调用视觉模型、不等待人工视觉检查，生产完成标记 VISUAL_SKIPPED 并记录 NOT_RUN；保留 deterministic Chromium/PNG 检查、数学 Agent 和 publication.review pending。可选 `visual=manual`（MANUAL_REVIEW）和 `visual=agent`（VERIFIED）。禁止宣称跳过即通过。
4. Generator 的失败反馈是结构化的（schema path、bundle pointer/token、communication errors/missing fields、math/visual issues、output_length usage）。局部文字错误允许受限 add/replace patch（最多24项，禁止删除、数组结构、公式、图形、routing 与布局修改），复杂内容仍返回完整双语 bundle。无效 patch 下一轮强制完整 bundle；任何修改后的候选必须重新完整校验及数学审核（相同内容可命中原有哈希缓存）。输出长度截断和 malformed content 进入有界修复循环，不把同一内容请求当基础设施故障重试；默认最多 8 轮修复、2 次基础设施重试。认证/权限 401/403 作为共享 runtime 致命错误立即停止领取新任务，不重复相同请求；安全消息不含 provider 原文或凭据。无法证明数学结论或需要新 SVG 时 BLOCKED；由独立维护任务修 Skill，不在生成中修改。没有无限重试。
5. 所有六版本真实资产、审核证据、publication schema 均完成后统一 seal。六槽位在任何写入前预检；所有普通产物写完后才写六份 publication.json，逐文件独占原子创建，绝不覆盖。跨六个目录无法保证事务式同时可见；崩溃时只允许依据 seal 哈希恢复。所有 publication 状态 reviewing、review.math/visual pending，机器 VERIFIED 不等于人工出版。不自动改写编辑审核状态、不自动推送、合并或社媒上传；只在本地当前 Git 分支生成明确范围的 commits。成品进入 main 后，Pages 按完整资产自动上线，审核状态独立保留。

### 数学优先 Loop

```mermaid
flowchart TD
    A[Generate bilingual candidate] --> B[Schema and communication preflight]
    B --> C{Math review pass?}
    C -->|Yes| D[Derive and render six editions]
    D --> E{Visual gate}
    E -->|Pass or manual pending| F[Seal, promote, final commit]
    B -->|Invalid| R[Bounded repair]
    C -->|Needs fix| R
    D -->|Content defect| R
    E -->|Needs fix| R
    R --> A
```

所有真实 Pi 调用仍分别审计提交；仅前置审核通过的候选进入六版本渲染。已有完成作品不被自动修改。更新脚本会改变未完成任务指纹，请先停止原 controller，再在原有本地 state 的同一 checkout 中运行 `run --all --sync`；同指纹任务与已完成封存继续受保护。新 checkout 缺少 seal 的已有资产不会自动复用或覆盖。

## 恢复与已有内容保护

状态在 `scripts/state/bundle-v2`（旧版单 edition 状态独立保留；不自动迁移）。POSIX 文件锁限制单控制器；SQLite 原子 claim；启动清理本 checkout 标签的遗留 Docker 容器。已生成候选、成功渲染、有效独立审查记录保存检查点。进程终止重跑恢复；镜像/模型配置/Skill/数据变化拒绝混用旧结果。每次模型日志和 provider 报告的 usage 保存在本地 logs（不提交，成本可能缺失）。本地 `usage-events.jsonl` 只保存角色、结果、call id 和数字 usage，不保存 thinking/raw 内容。

```bash
# 原检查点继续
python -m scripts.cli retry --key PRI-G01-S1-C01-001
# 仅六槽位均为空才允许归档旧检查点并从头重新生成
python -m scripts.cli retry --key PRI-G01-S1-C01-001 --restart
# 源数据/Skill/脚本等指纹改变后，未落盘的任务显式重规划
python -m scripts.cli replan --topic PRI-G01-S1-C01-001
python -m scripts.cli run --topic PRI-G01-S1-C01-001
# 全量 baseline 对账；已完成 seal 匹配的 topic 复用
python -m scripts.cli run --all --concurrency 2 --sync
```

已有任意不同版本文件均阻塞整组六版本。仅 seal 完全匹配的部分写入可以继续。旧版已有笔记不自动改写；需要人工备份和另行批准迁移。`verify --all/--topic` 对照 seal 检查完成槽位完整性；人工修改 review.md/publication.json 后会显示 CHANGED，这是提示，不是自动覆盖或数学判断。不能在运行过程中手动编辑仓库或另一个进程修改同一 checkout。跨文件系统硬链接会安全失败；state 与 notes 应在同一文件系统。

## 配置

`scripts/config/default.json`：默认 `model=iagent/iagent/standard`、thinking=high、concurrency=2、mode=student-feed、visual=skip、scale=1（1080×1440）、repair_rounds=8、infra_retries=2、max_output_tokens=32768、credential_env=[IAUTO_API_KEY]。可复制为 `scripts/local.json`（gitignored）并用 `--config scripts/local.json`，必须置于子命令之前。scale=2 则 2160×2880。跨学段默认高中目标受众（非正式年级标注），可设 cross_level_stage；A-Level 按 kind 路由。没有独立 CAS 证明引擎；数字/MathML/结构校验不是双语语义证明，仍需独立审核和人工终审。建议先从 1 到 10 再全量，观察调用成本、图片能力、双语输出 token 长度、字体/PNG 磁盘容量。仓库验收自行按顺序运行：

```bash
python tools/catalog.py
python tools/scaffold.py
python tools/build_site.py
python -m unittest discover -s tests -v
```

详见 REVIEW.md 逐文件审查、测试与已知限制。

## 每次 Agent 完成后的本地 Git commit（必需）

建议先从 main 创建生产分支：`git switch -c production/math-notes`。请设置 Git user.name/user.email，确保没有已有暂存变更。运行器将本地队列绑定当前分支；运行过程中不要切分支、手工 git add/commit 或编辑成品。每个实际 Pi 调用（初次生成、修复、数学审核、逐页视觉审核、probe，包括失败退出）都先将独立审计 JSON 写入 `scripts/audit/<topic>/<fingerprint>/<call-id>.json` 并立即 commit，再推进流水线。记录角色、模型、thinking、输入/输出摘要、页码、结果和安全 usage；只保存通过结构校验且大小受限的教学 JSON 或审核结果，不提交 raw JSONL、thinking、prompt、凭据或 stderr。校验失败的输出仅保留摘要/状态。缓存命中不重复发起 Pi，也不产生虚假 Agent commit。六版本通过整体 gate 后，另外提交全部实际 JSON/HTML/PNG/审核文件，不包含其它任务或用户文件。所有 commit 均为本地，绝不自动 push。Git 提交使用串行锁、明确路径白名单、独立 durable pending/outbox 和 HEAD/index 内容校验；禁止 git add .、reset、force 或 amend。外部 Git 短暂占用 `index.lock` 时只做有界等待重试，绝不删除锁、reset 或 amend。Git hooks 为确保隔离而在运行器 Git 命令中禁用，已有 Git 签名配置仍生效。若 Git 失败停止继续调用，重跑在相同分支恢复 pending commit；不要手动删除 outbox 或 reset。进程被强制终止在模型返回与持久 outbox 之间的极短窗口时，可能需重新调用该 Agent；不宣称与远程 API 存在原子事务。旧 v2 已完成且未提交的任务不会自动迁移，须人工检查。审计记录会增加仓库大小，逐页审核的 commit 数随卡片数增加。

生产运行期间，root 只应监控本地日志和 SQLite，不要在活跃模型调用中运行 `git status` 或其他会刷新 Git index 的命令。main 新增 topic Schema 校验；doctor 已适配，网站按完整有效成品自动提供下载，编辑审核状态仍为 reviewing。

### 网站 BLOCKED 快照

生产控制器停止后运行 `python -m scripts.export_blocked`，从本地 SQLite 只读导出 BLOCKED ID（不包含原始错误、prompt 或凭据）。检查并提交 `data/production-blocked.json`；main 构建自动更新仪表盘。当前队列未覆盖的既有条目保留；六版本资产通过校验后自动从网站 BLOCKED 列表移除。该快照不是实时队列。

### 显式耗尽恢复与历史资产保护（2026-12-04）

先优雅停止 controller 并确认 finished=true，再更新代码。**不要先全量 --sync**：代码变更会改变 fingerprint，并可能归档尚可恢复的旧 checkpoint。

```bash
scripts/.venv/bin/python -m scripts.cli inspect --topic PRI-G02-S1-C04-003
scripts/.venv/bin/python -m scripts.cli retry --key PRI-G02-S1-C04-003 --repair
# 或提交修订后的完整双语源 JSON（不要直接改 ready 单版）
scripts/.venv/bin/python -m scripts.cli retry --key PRI-G02-S1-C04-003 --repair --candidate /path/to/bilingual.json
scripts/.venv/bin/python -m scripts.cli inspect-existing --topic PRI-G01-S1-C01-001
scripts/.venv/bin/python -m scripts.cli recover-seal --topic PRI-G01-S1-C01-001
scripts/.venv/bin/python -m scripts.cli verify --topic PRI-G01-S1-C01-001
```

普通 retry 不会重置 exhausted round；--repair 显式续写一次有界预算。仅 repair budget exhausted、checkpoint 确实耗尽、六槽位为空、无 seal、原双语草稿与反馈存在时允许。若仅 runner/Skill 哈希漂移，保留旧工作、日志、审核缓存，新目录仅继承未验证草稿及反馈；源、路由、runtime 或目标路径变化则拒绝。--candidate 在入队前检查双语 schema/结构，仍必须执行正常独立数学审核及真实渲染。另存 archive/recovery 快照，不删除原 work。入队不等于启动任务。

inspect-existing 检查六版本 schema、路由、publication、PNG 真文件/哈希/解码/尺寸、跨语言结构及同语言三平台正文；不生成 seal，不宣称独立数学或视觉通过。recover-seal 仅恢复原始 fingerprint 的可信 seal、原 ready inventory、实际六槽位完全匹配并通过资产检查的 BLOCKED 记录，保留原 fingerprint，状态 MANUAL_REVIEW。没有可信原 seal 的历史作品继续保护，必须另行提供独立复核及接纳证据。以上命令均使用 controller_lock，不手改 SQLite、不中途重启或覆盖笔记。

### 资产生命周期与可重放恢复事务

升级后，耗尽预算的任务在 sync 中维持 BLOCKED；未封存、空槽位且仅 Skill/runner 漂移的有效 checkpoint 可继承，保留 round、attempts、terminal 状态与反馈。新指纹不继承旧审核、runtime 或渲染缓存。恢复 journal 在 checkpoint 写入前持久化，启动前重放已授权的事务；旧工作及 archive 不删除。

先停机再执行以下单主题命令（不授权自动全量生产）：

```bash
scripts/.venv/bin/python -m scripts.cli adopt-existing --topic PRI-G01-S1-C01-001
scripts/.venv/bin/python -m scripts.cli revise --topic PRI-G02-S1-C06-001 --candidate /path/to/bilingual.json
# revise 返回 revision ID，先查看 state/bundle-v2/revisions/<topic>/<revision>/ready 六套成品。
scripts/.venv/bin/python -m scripts.cli apply-revision --topic PRI-G02-S1-C06-001 --revision <revision>
# 完整检查后，仅提交该 topic 目录（包括合法删除的旧页；旧文件已经独立归档）。
git add -A -- 'notes/primary/g02/s1-c06-整理与提高/PRI-G02-S1-C06-001'
git commit -m 'notes(PRI-G02-S1-C06-001): apply reviewed revision'
scripts/.venv/bin/python -m scripts.cli reseal --topic PRI-G02-S1-C06-001 --revision <revision>
scripts/.venv/bin/python -m scripts.cli verify --topic PRI-G02-S1-C06-001
```

adopt-existing 要求 BLOCKED、现有完整六版与 Git HEAD 完全一致、当前 Skill 生成 HTML 字节完全一致、独立新数学 Agent PASS、真实浏览器导出审计 PASS、解码 PNG 像素与重渲染一致；若字体/浏览器/Skill 漂移则拒绝接纳，保留原资产，必须另行审查。已存在 publication 原样保留。独立视觉 Agent 仅在 visual=agent 时运行，其他模式明确 NOT_RUN。接纳/修订不会自动升级 published。

revise 要求完成状态及原 seal 匹配，先做独立数学、通信、六版真实渲染，保存不可覆盖的原资产副本和新版本。apply-revision 是显式授权动作，以持久 intent 和逐槽位旧目录移动/新目录安装实现可重放；同一文件系统，不声称六目录原子切换。中断后再次调用同一 apply-revision；生产被阻止，直至 scoped Git commit 与 reseal 成功。reseal 核对六版 Git HEAD、原资产与新资产 inventory、真实审核证据哈希，使用独立 asset_revision fingerprint 保存旧 seal。无跨 SQLite/Git/文件系统原子事务承诺。任何人工冲突或代码版本改变均停止，保留现场及归档；不得擅自删除 marker。此阶段仍需用户明确执行本地应用及提交，不会从 GitHub 远端直接修改本地队列。

质量检查：verify_assets 验证实际重构 HTML 与解码 PNG，严格像素比较跨环境可能拒绝；review_coverage 仅输出源主题范围及术语命中，不能代替语义审核；layout_preflight 使用 Skill 原有 planner 及实际 export 的页级错误，不修改阈值。新增测试使用临时 Git/SQLite/合成 fixture 检查故障恢复，另用真正 Chromium 在临时目录验证六版资产重现。测试 fixture 不属于真实笔记或人工审批。


### P0 triage and migration preflight (2026-12-08)

- `python -m scripts.cli triage --all` or `triage --topic ID`: read-only classification of local BLOCKED/FAILED rows; reports categories and limited checkpoint evidence, never raw errors or recovery authorization. No automatic retries.
- `python -m scripts.cli migration-preflight --source-sha OLD_LOCAL_BRANCH_SHA --target-sha MAIN_SHA`: after the original controller has safely stopped and pending transactions have been resolved, check out main and run with exact local commit IDs. This does not change branch binding, create seals, or start production. A conflict requires manual reconciliation; an eligible report is not permission to edit git-branch.json. After reviewing the returned plan_sha, explicitly invoke migration-apply with the same --source-sha, --target-sha and --plan-sha. It backs up SQLite, verifies Git blob bytes, persists intent, changes only branch binding and writes a receipt. If interrupted, replay the identical command. A pending intent blocks ordinary controller mutations. Never edit the binding manually. No automatic production is authorized.
- Changed incompatible input refresh retains old work at its original fingerprint path; archive records describe the transition. An existing target work directory refuses refresh. Do not garbage-collect old evidence.
- New production diagnostics reject explicit bilingual conflicts in supported numerical comparisons, percent changes, numeric bounds and recognized length units. Unsupported grammar, quantifiers and compound units still require independent review.

- `retry --restart` now journals the exact old work inventory and original queue row before archive rename; replay accepts only matching before/after states. Sealed work must use promotion recovery even if slots are empty. Do not delete pending receipts.

### P0 closeout: rollback and semantic corpus audit

- `migration-rollback --plan-sha PLAN --receipt-sha SHA256`: explicit binding-only rollback while exact target main remains checked out. It verifies the original completed receipt and backup, unchanged queue, original source ref and exact sealed bytes in both trees. If any evidence changed, stop for manual reconciliation. Do not restore the SQLite backup over newer production data. A pending rollback is replayed with the identical arguments.
- `python tools/audit_semantic_corpus.py --output /tmp/semantic-corpus.json`: read-only catalog and all tracked content coverage; reports structural, unit, solution-count and symbolic declaration candidates. No raw model logs and no publication or state mutation. Hits are unadjudicated, not measured false positives or proof of correctness.
- Typed layout issue identity can survive page reorder for unique title/purpose or linked question/answer anchors. Exact block/formula/figure hashes expose potential split lineage; ambiguous duplicate units and changed anchors are not inferred to be identical. Curriculum coverage delta is advisory.
