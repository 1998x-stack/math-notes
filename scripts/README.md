# Pi Agent Loop · 数学笔记批量生产

仅本目录为自动化编排层，不修改 data、notes 占位体系、Skill、站点或 CI。运行时才会向指定 notes 版本目录写入已验证产物。**必须使用仓库 .pi/skills/math-note-design/SKILL.md**；Pi 显式加载该 Skill，并把实际 Skill、references、schema、profiles、AGENTS.md 与单条 catalog 记录作为输入。Python 复用 Skill 的 communication.py/build.py/export.py。不存在替代渲染器。

## 1. 本地准备（Linux/macOS/WSL，Python 3.11+）

```bash
python -m venv scripts/.venv
source scripts/.venv/bin/activate
pip install -r scripts/requirements.txt
pip install -r .pi/skills/math-note-design/requirements.txt
python -m playwright install chromium
docker build -t math-notes-pi:local -f scripts/Dockerfile scripts
```

Docker 必须运行。若 Pi 包名称/版本与你的本地 Pi 不一致，用 `--build-arg PI_PACKAGE=你的包名@固定版本` 构建；需要支持 `--no-mcp --no-tools --skill --mode json` 等。默认 Dockerfile 使用 npm 包，未锁定版本，建议在本地确认后固定。不要挂载完整 ~/.pi 或整个仓库。模型注册读取 ~/.pi/agent/models.json，亦可传 `--models /path/to/models.json`（放在子命令前）。保留你真实的 iagent provider baseUrl、api、model 配置，standard 必须声明 reasoning:true；视觉模式还要求 input 包含 image。apiKey 使用环境变量名称，例如 IAGENT_API_KEY，不能是明文、shell 表达式。配置中的 credential_env 可按你的实际变量名调整，运行前 export 对应变量。脚本只将 iagent provider 配置传入独立容器，不使用其他 provider 或用户扩展。若 iagent 必须通过自定义扩展注册，当前版本不支持；请改用兼容 models.json 的注册方式。Docker bridge 默认不提供严格的 API-only 出口白名单；如果需要，请自行使用已配置出口 ACL 的 Docker network，并通过 local.json 指定 network。禁止给容器挂载 Docker socket。

```bash
python -m scripts.cli doctor
python -m unittest discover -s scripts/tests -v
python -m scripts.cli plan --all --dry-run
python -m scripts.cli run --topic PRI-G01-S1-C01-001
python -m scripts.cli run --all --limit 10 --concurrency 2
python -m scripts.cli run --all --concurrency 2 --resume
python -m scripts.cli status
python -m scripts.cli inspect --topic PRI-G01-S1-C01-001
```

doctor 检查实际模型注册、CLI flags、Chromium 和目录；不发起模型请求，不能证明 provider 的 high thinking 或图像能力。先单条实测再批量。默认 2 个 Worker，上限 2；数学审核、逐页视觉审核与创作使用独立 Pi 进程，仍在同一个并发上限内。视觉每页单独提交全尺寸与 360px 两张 PNG，调用次数较多。若模型没有可靠图像能力，复制 default.json 为 scripts/local.json 并设置 visual:manual，再使用 `python -m scripts.cli --config scripts/local.json run --all ...`。此时状态为 MANUAL_REVIEW，不假称完成视觉审核。

## 2. 任务边界与状态

- 复用 tools/catalog.py 的 load、note_dir、language_slot、variant_id；仅 data/topics 是任务来源。先修顺序仅作为队列偏好，不是依赖完成屏障；候选不升级为先修。
- 每个 ID+物理 edition slot 唯一任务。默认 zh-CN/xiaohongshu；可指定 --language / --platform；只有显式 --all-editions 才规划 6 槽。跨学段默认高中受众，不伪造年级，可改 cross_level_stage。A-Level 优先按 kind=a_level。
- 模型只获得单知识点、必要前置标题、Skill、当前候选/反馈和当前 PNG；完全禁用 Pi 工具和扩展。容器只读、无仓库/其他任务挂载，无宿主 shell。生成的是 JSON，不是代码；宿主使用现有 Skill 确定性渲染。
- scripts/state/jobs.sqlite3、work/、logs 为本地忽略目录。全局 POSIX 文件锁防止重复 Controller；SQLite 原子 claim；崩溃后 run 自动恢复。候选检查点保存，重启时复用候选并重新渲染审核；已封存产物只在哈希一致时继续提交。
- 默认最多 3 次内容修复、2 次基础设施重试；阻塞、失败记录在状态库。已完成任务不重复运行；已有不同内容的 slot 永不覆盖。输入/Skill/配置指纹变化拒绝静默重排。
- 对 FAILED/BLOCKED，查看 checkpoint 与审查 JSON 后 `python -m scripts.cli retry --key PRI-G01-S1-C01-001:xhs-zh-cn` 再 run 同一任务。若修复预算耗尽，原 checkpoint 仍保留，须先手动备份并删除该任务的 checkpoint.json 才能重新创作；不要删其他任务。若输入指纹变化，需要人工备份并迁移本地状态数据库；本版不提供自动覆盖或 reset。
- 只允许 content.json、note.html、review.md、publication.json、png/manifest.json、card-NN.png。校验图片哈希/尺寸/顺序/实际 PNG，拒绝符号链接、意外资产和非一致的已有文件。publication.json 最后独占创建，崩溃时可根据 sealed hashes 恢复；不覆盖旧笔记。
- 生成器和数学审查不允许修改 data 或公共 Skill。如果必须新增准确的 SVG，返回 needs_skill_extension，由独立维护任务解决。所有图形必须来自现有受支持的 SVG 预设。
- VERIFIED 代表机器流程通过，MANUAL_REVIEW 代表尚待人工视觉检查。publication.json 一律 reviewing，review.math/visual 一律 pending，review.md 记录真实机器审查与未执行的人审；**绝不自动 published、推送或社媒发布**。正式发布遵循仓库 AGENTS.md 的数学和视觉人工审核要求。

## 3. 全库验收（本地生成后自行执行）

```bash
python tools/catalog.py
python tools/scaffold.py
python tools/build_site.py
python -m unittest discover -s tests -v
```

全量 850 条只是当前规模，运行时动态读取。留意模型调用成本和 PNG 磁盘空间。默认 scale=1（1080×1440）；配置可改为 2。没有伪造的费用、发布或评测数据。

## 4. 配置与限制

默认值见 config/default.json。使用 scripts/local.json 自定义（已忽略）。目前使用单 Controller + 两线程，不是分布式队列；网络出口需要本地 Docker 配置；模型输出及视觉判断仍需要人工终审。此仓库版本不包含独立 CAS 数学证明引擎；数学复核是独立 Agent 加实际 Skill 校验。Pi JSONL 日志可能包含知识点与模型输出，按本地敏感数据管理，不提交。使用独立 provider API key，不要传入其它环境变量或用户凭据。
