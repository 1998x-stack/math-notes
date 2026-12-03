# Pi Agent Loop · 一知识点六版本自动生产（v2）

**任务单位是 topic_id，不是语言或平台。** 使用仓库实际 `.pi/skills/math-note-design/SKILL.md`。当前 main 规划 852 个知识点 / 5112 个版本；实际数量以 catalog 为准。每次一个独立 Pi Generator 会话返回 `{"zh-CN": deck, "en": deck}`；两个 deck 使用同一教学设计和相同数学内容。Python 根据语言和 platform 字段确定性派生六个版本。所有平台使用原 Skill profiles 注脚，不额外编造内容、主题或页脚。网站仍可保留默认中文/小红书。禁止拆分为单平台独立创作。

## 安装及预检（Linux/macOS/WSL；Python 3.11+、Docker、Chromium）

```bash
python -m venv scripts/.venv
source scripts/.venv/bin/activate
pip install -r scripts/requirements.txt
pip install -r .pi/skills/math-note-design/requirements.txt
python -m playwright install chromium
docker build -t math-notes-pi:local -f scripts/Dockerfile scripts
# 建议按你的实际 Pi 版本固定 --build-arg PI_PACKAGE=包名@确切版本
python -m scripts.cli doctor
python -m unittest discover -s scripts/tests -v
```

Pi 默认 npm 包为 @earendil-works/pi-coding-agent；如本地使用原包或特定版本，可通过 PI_PACKAGE 指定。默认 Dockerfile 未锁定 npm 版本。doctor 会检查已构建镜像、实际 CLI flags、模型注册、catalog/views/六槽位和 Chromium；不调用模型，不能证明 provider 实际支持 high 或图像。首次运行会锁定当前镜像 ID，并记录镜像、Pi 版本和模型配置摘要；同一任务不能混用不同运行器。Pi 独立容器明确加载指定 Skill，另外把真实 SKILL.md、references、content schema、profiles、AGENTS.md、单条 topic 及关联前置标题作为附件传入。模型工具完全关闭；没有完整仓库、其他 notes/data、Git 凭据或宿主 Shell 挂载。使用受信任的 Docker 镜像，默认 bridge 不是严格 API-only 出口白名单；生产可设置已限制出口的专用 Docker network。禁止 host/container 网络。不要挂载 Docker socket。

默认模型配置 ~/.pi/agent/models.json，也可传 --models /path/to/models.json（子命令之前）。真实 iagent provider 必须能通过 models.json 注册 standard，reasoning:true，视觉模式要求 input 包含 image。apiKey 必须是配置 credential_env 中的环境变量名（默认 IAGENT_API_KEY），不能是明文或 shell 表达式。export 真实变量后运行。只提取 iagent 的 standard，不挂载 ~/.pi 或其他 provider。若 iagent 依赖自定义 extension 或主机 localhost，请先提供容器可达且兼容 models.json 的 endpoint；不提供宿主无隔离回退。模型配置中的其他 headers 等仍由用户自己管理，不应加入多余凭据。未执行实际模型/视觉探测，建议先单条试跑。

## 使用

```bash
python -m scripts.cli plan --all --dry-run
python -m scripts.cli run --topic PRI-G01-S1-C01-001
python -m scripts.cli run --all --limit 10 --concurrency 2
python -m scripts.cli run --all --concurrency 2 --resume
python -m scripts.cli status
python -m scripts.cli inspect --topic PRI-G01-S1-C01-001
python -m scripts.cli verify --all
```

--limit 是知识点数（10 = 60 个版本）。--stage 可选择 primary/junior/senior/cross-level。已删除独立语言/平台选择：一个任务必须做齐六版本。默认全局双并发（最多两个正在工作的 Pi 容器）；每个 Worker 依次处理一个 topic，Generator、Reviewer、Fixer 使用独立进程。已完成任务不重复执行，resume 自动恢复，无需额外标志。计划仅使用 catalog 的权威 JSONL，路径从 note_dir/language_slot/variant_id 计算。先修顺序为调度偏好，不是全部先修完成的强制屏障；不推断候选依赖。

## 整体门禁

1. Generator 同一次响应生成双语 bundle，共用主题、卡片数、顺序、布局、purpose、图形、block 结构、tone、role、question_id/answer_to 和数学表达。允许本地化文字及 MathML mtext，显式数字在对应字段保持相同。
2. bundle.py 逐项检查结构和 MathML 树，严格相同语言平台只改 platform。脚本使用 Skill communication.py/build.py/export.py 真正导出六套 PNG。另比较同语言三平台的实际 HTML，除 footer 与 data-platform 标识外必须一致。现有 Skill 可能对中英文应用不同字体/换行；目标是同一视觉系统，而不是不同语言像素完全相同。若排版溢出，修复双语 bundle，不私自改 renderer。
3. 独立数学 Agent 同时审核双语语义、例题/答案/定义域/边界/图形/来源，覆盖所有卡片；独立视觉 Agent 对六版本每页实际 PNG + 360px 缩略图审核，每次核验 edition/page。首个版本的每页审核附加真实六版同页缩略图矩阵，要求跨版本视觉一致性确认（不额外启动 Agent）；全量视觉成本较高；缓存按输入和图片哈希复用。人工终审仍必要。模型不支持图像时可用 visual:manual，明确标记 MANUAL_REVIEW，禁止宣称完成视觉审核。
4. 每轮失败反馈给 Generator，修复须返回完整双语 bundle；默认最多 3 次修复、2 次基础设施重试。无法证明数学结论或需要新 SVG 时 BLOCKED；由独立维护任务修 Skill，不在生成中修改。
5. 所有六版本真实资产、审核证据、publication schema 均完成后统一 seal。六槽位在任何写入前预检；所有普通产物写完后才写六份 publication.json，逐文件独占原子创建，绝不覆盖。跨六个目录无法保证事务式同时可见；崩溃时只允许依据 seal 哈希恢复。所有 publication 状态 reviewing、review.math/visual pending，机器 VERIFIED 不等于人工出版。绝不自动发布、推送、合并或社媒上传；只在本地当前 Git 分支生成明确范围的 commits。

## 恢复与已有内容保护

状态在 scripts/state/bundle-v2（旧版单 edition 状态独立保留；不自动迁移）。POSIX 文件锁限制单控制器；SQLite 原子 claim；启动清理本 checkout 标签的遗留 Docker 容器。已生成候选、成功渲染、有效独立审查记录保存检查点。进程终止重跑恢复；镜像/模型配置/Skill/数据变化拒绝混用旧结果。每次模型日志和 provider 报告的 usage 保存在本地 logs（不提交，成本可能缺失）。

```bash
# 原检查点继续
python -m scripts.cli retry --key PRI-G01-S1-C01-001
# 仅六槽位均为空才允许归档旧检查点并从头重新生成
python -m scripts.cli retry --key PRI-G01-S1-C01-001 --restart
# 源数据/Skill/脚本等指纹改变后，未落盘的任务显式重规划
python -m scripts.cli replan --topic PRI-G01-S1-C01-001
python -m scripts.cli run --topic PRI-G01-S1-C01-001
```

已有任意不同版本文件均阻塞整组六版本。仅 seal 完全匹配的部分写入可以继续。旧版已有笔记不自动改写；需要人工备份和另行批准迁移。verify --all/--topic 对照 seal 检查完成槽位完整性；人工修改 review.md/publication.json 后会显示 CHANGED，这是提示，不是自动覆盖或数学判断。不能在运行过程中手动编辑仓库或另一个进程修改同一 checkout。跨文件系统硬链接会安全失败；state 与 notes 应在同一文件系统。

## 配置

`scripts/config/default.json`：默认 model=iagent/standard、thinking=high、concurrency=2、mode=student-feed、visual=agent、scale=1（1080×1440）。可复制为 scripts/local.json（gitignored）并用 --config scripts/local.json，必须置于子命令之前。scale=2 则 2160×2880。跨学段默认高中目标受众（非正式年级标注），可设 cross_level_stage；A-Level 按 kind 路由。没有独立 CAS 证明引擎；数字/MathML/结构校验不是双语语义证明，仍需独立审核和人工终审。建议先从 1 到 10 再全量，观察调用成本、图片能力、双语输出 token 长度、字体/PNG 磁盘容量。仓库全量验收自行运行：

```bash
python tools/catalog.py
python tools/scaffold.py
python tools/build_site.py
python -m unittest discover -s tests -v
```

详见 REVIEW.md 逐文件审查、测试与已知限制。

## 每次 Agent 完成后的本地 Git commit（必需）

建议先从 main 创建生产分支：`git switch -c production/math-notes`。请设置 Git user.name/user.email，确保没有已有暂存变更。运行器将本地队列绑定当前分支；运行过程中不要切分支、手工 git add/commit 或编辑成品。每个实际 Pi 调用（初次生成、修复、数学审核、逐页视觉审核，包括失败退出）都先将独立审计 JSON 写入 `scripts/audit/<topic>/<fingerprint>/<call-id>.json` 并立即 commit，再推进流水线。记录角色、模型、thinking、输入/输出摘要、页码、结果；只保存通过结构校验且大小受限的教学 JSON 或审核结果，不提交 raw JSONL、thinking、prompt、凭据或 stderr。校验失败的输出仅保留摘要/状态。缓存命中不重复发起 Pi，也不产生虚假 Agent commit。六版本通过整体 gate 后，另外提交全部实际 JSON/HTML/PNG/审核文件，不包含其它任务或用户文件。所有 commit 均为本地，绝不自动 push。Git 提交使用串行锁、明确路径白名单、独立 durable pending/outbox 和 HEAD/index 内容校验；禁止 git add .、reset、force 或 amend。Git hooks 为确保隔离而在运行器 Git 命令中禁用，已有 Git 签名配置仍生效。若 Git 失败停止继续调用，重跑在相同分支恢复 pending commit；不要手动删除 outbox 或 reset。进程被强制终止在模型返回与持久 outbox 之间的极短窗口时，可能需重新调用该 Agent；不宣称与远程 API 存在原子事务。旧 v2 已完成且未提交的任务不会自动迁移，须人工检查。审计记录会增加仓库大小，逐页审核的 commit 数随卡片数增加。

main 新增 topic Schema 校验；doctor 已适配，原网站仅把 published 作为可下载内容，自动审核后仍为 reviewing。
