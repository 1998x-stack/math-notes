# v2 逐文件审查记录

范围：仅 scripts/。以现有 math-note-design Skill 与 catalog 契约为准。静态代码审查及测试用例编写，不等于实际 Docker/模型测试。

| 文件 | 重点问题 | 处理 |
|---|---|---|
| __init__.py | 包入口 | 保持最小、无导入副作用 |
| .gitignore | 本地状态、日志、凭据配置 | state、local.json、venv、pycache 排除；禁止将真实 models.json 放入仓库 |
| Dockerfile | 原 npm 包/安装脚本、可复现 | 当前包名，ignore-scripts，可指定精确包版本；doctor 检查实际镜像 |
| requirements.txt | 运行时 JSON/PNG 校验 | jsonschema、Pillow；另安装原 Skill requirements，Chromium 不重复封装 |
| config/default.json | 旧单语言、平台默认值导致六次独立创作 | 删除独立选择，固定六槽，模型、thinking、并发上限校验 |
| core.py | 任务粒度、路径越权、旧成品覆盖、半写入 | topic_id 键，canonical note_dir，六槽唯一性、输入指纹、真实文件白名单、symlink 检查、预检全部槽位、所有 manifest 最后创建 |
| bundle.py | 跨语言/平台结构、数学和设计一致性 | 双语 schema + MathML tree + 结构/带符号数字与关系符号校验；平台确定性派生；不允许自定义 footer |
| queue_db.py | 重复领取、旧状态混用、排队顺序 | SQLite WAL/BEGIN IMMEDIATE；顺序累加；v2 单独状态；单 Controller 锁下恢复 |
| pi_runtime.py | ambient 配置、CLI flags、错误、超时、残留容器 | 只读 Skill、单任务输入、no-tools/独立会话、显式 skill、按 CLI 检测 no-mcp、严格 provider/model 验证、镜像锁定、限长日志、标签清理与失败停止 |
| workflow.py | 生成与审核不独立、视觉假通过、错误重做、逐槽发布 | 一次双语生成、六槽真渲染、同语言非 footer HTML 一致性、独立数学+逐页视觉+六版同页缩略图比较、缓存绑定内容/图片哈希、整组修复与 seal、人工出版门禁 |
| cli.py | 双并发、恢复、修改后重规划、最终检查 | 单控制器/两个 Worker、run/plan/inspect/status/retry/replan/verify、显式 restart 归档不覆盖、错误非零退出 |
| prompts/generate.md | 语义漂移、来源杜撰、错误图形 | 双语同 storyboard 同数学、使用 Skill、反馈整组修复、必要时 blocked |
| prompts/review_math.md | 单语/自审、仅宣称 pass | 独立会话，要求双语全页、复算和语义等价的具体证据 |
| prompts/review_visual.md | 未看图也 pass、串页 | 真实全图和手机缩略图，指定 variant/page 的覆盖证明，不可用时 blocked |
| tests/__init__.py | 测试包 | 保持空文件 |
| tests/test_pipeline.py | 验证任务边界、数学结构、双并发领取、恢复 | 新增六槽派生、MathML 差异、数值差异、队列并发、模型 identity、冲突全槽预检、中断恢复、越权和审查失败测试；增加 FakePi/fixture renderer 全流程及封存恢复测试（非真实渲染） |
| README.md | 文档与实现不一致 | 更新全部六版本运行、安装、配置、恢复、限制说明 |

## 未验证及后续风险

- 本次无法从当前运行环境直接克隆 GitHub（DNS 不可用），但通过 GitHub connector 逐字转录并逐一核对最终 6 个主要 Python 模块（core.py、bundle.py、queue_db.py、workflow.py、pi_runtime.py、cli.py）和 default.json 的 Git Blob SHA。全部主要 Python 模块 py_compile 成功；在隔离的两知识点 catalog/schema fixture 上 5 项核心测试 + 2 项 workflow 测试通过，额外 signed/full-width 数字 token、CLI dry-run（2 topics/12 editions；limit 1 为 1 topic/6 editions）、Pi JSONL parser、受限 Docker 命令与模型 registry fixture 检查通过。模拟 Pi/renderer 全流程验证整组修复、六版本写入、封存重跑无模型调用、非 footer HTML 差异拦截。这些是源码级/fixture 检查，不是真实 Skill 渲染、全库单元测试、Docker build、Pi API 或真实视觉审核。需本地 doctor + unittest + 单条实际生成，成功后再批量。
- Pi 版本、iagent 注册方式、high thinking 实际行为、图片附件传递及 provider 上下文/输出 token 上限仍需实测。npm 未锁定版本，可通过 build arg 固定；默认 visual agent 无真实图片支持则拒绝运行。
- 仅静态结构不证明翻译语义、数学证明或图形正确。自动 Reviewer 是代理审查，保留人工审核。现有 Skill SVG 预设不足时阻塞，不自动改 Skill。
- 全六版本逐页视觉可能产生较多调用，未实测真实成本。断点缓存只在输入/图片哈希一致时复用。每个平台 CSS 由原 Skill 控制，不保证中英像素级相同。
- Docker bridge 不提供严格外网出口控制；在可信本机和镜像上运行，可配置限制出口的网络。文件提交逐文件原子、六目录非原子事务，seal 负责恢复。用户不能在运行时并行手工改写同一 checkout。

### 离线核对（最终代码）

| 模块 | Git Blob SHA（与隔离测试源码完全一致） |
|---|---|
| core.py | baca1a1ef5cbe8efdc94b9aab32b26e68c3cd584 |
| bundle.py | 392a0c1e26ca1b4fd5a149a69a558f677542f094 |
| queue_db.py | ccbf832f9798ef949216faf4444341ceaeadd1de |
| workflow.py | 258b619def0c8d8d3f41576c78a244bb9609c9c7 |
| pi_runtime.py | 55d4f822a9dba2b95188fd5a1e0b0097a5382d45 |
| cli.py | 9843131fbd2d283a45c3beaa5518d8f2513bf44c |

未使用用户真实 API key，未生成正式笔记，未修改 notes/data/Skill。fixture 测试中的图片、审核和清单均明确为模拟测试资产，不可用于正式发布。

## Git commit 扩展与 main 适配

- `git_journal.py`：本地独立审计事件、串行 commit、白名单、HEAD/暂存区哈希、durable outbox/pending、错误停止；逐调用记录 + 六版本成品 commit。禁止全局 add/reset/push。运行器 Git hooks 禁用以避免副作用；签名配置保留。崩溃发生在远程调用返回和 outbox 持久化之间无法保证 exactly-once。
- `pi_runtime.py`：每个实际完成调用先 commit 结构化审计证据，再返回；失败只保存错误类别，不保存 stderr。`workflow.py`：六版本安全入库后独立 commit，封存重跑幂等。`cli.py`：Git preflight、pending 恢复、绑定当前分支，适配 main 的 topic JSON Schema/URI 校验。`core.py`：topic schema 纳入指纹。
- main 相对原知识库分支增加 13 个提交，更新了数据、AGENTS、站点和校验；catalog 接口、publication schema 和现有 Skill profiles 保持兼容。当前规划 852 条 / 5112 槽位，动态读取，不硬编码。此次只修改 scripts/。
