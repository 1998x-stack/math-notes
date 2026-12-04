# Math Notes · 数学知识图书馆

> 从知识点目录到可阅读、可验证、可下载的数学笔记。以数学正确性为第一原则，以独立知识点为最小生产单元，长期增量维护。

**项目网站（GitHub Pages）**：https://1998x-stack.github.io/math-notes/  
**知识库**： [JSONL 原始分片](data/topics/) · [CSV / 领域索引](data/views/) · [导入报告](data/import-report.json) · [数据契约](schemas/topic.schema.json)  
**生成 Skill**： [Pi math-note-design v4.0.0（含最新微信品牌配置）](.pi/skills/math-note-design/SKILL.md) · [Claude 镜像](.claude/skills/math-note-design/SKILL.md)

## 1. 愿景与初始数据

| 范围 | 初始记录 |
| --- | ---: |
| 小学正式课程 | 211 |
| 初中正式课程 | 200 |
| 高中正式课程 | 111 |
| 小学奥数 | 114 |
| A-Level P1 | 6 |
| 独立数学探索 | 19 |
| **合计** | **661（原始导入）** |

**当前规划知识库：1,138 条（661 条原始导入 + 477 条编辑增补）。** 此前 852 条基线扩充了 82 条（小学/初中/高中各 24 条，跨学段 10 条），并为现有 143 条 A-Level 9709 编辑候选补全公式参考和关联词；历史 33 条领域纠错仍保留。新增均为编辑拆分/补充，不代表教学出版社或考试局逐条核定。 [数据复核报告](data/review-report.json) · [后续缺口清单](data/review-backlog.json)。累积新增：小学 82、初中 81、高中 126、跨学段 14、A-Level 174；补充课程年级未核定，不冒充原教材章节。

初始知识点来自 [manim_math 固定版本](https://github.com/1998x-stack/manim_math/tree/313f1c0b2265640651795ec4ea65b91886c6ffb3)，导入前的 [完整目录](https://github.com/1998x-stack/manim_math/tree/53e651f6dcf0e4606845a03988f0a9dd2f0a382d/math-notes/catalog)。目录记录不等于完成笔记：106 项奥数规划原本缺详细描述，现已补写独立教学提纲，保留 source.original_description=null 与 source.description_origin=editorial_outline，未冒充原始描述。所有提纲均待独立数学审核。六年级小学和初中两套课程均保留。A-Level 9709 当前拟拆分 180 个教学条目（P1 39、M1 23、P2 25、P3 43、S1 24、S2 26），课程体系按 [Cambridge 2026–2027 syllabus](https://www.cambridgeinternational.org/Images/697427-2026-2027-syllabus.pdf) 划分，非教材原文或已审核成品。原始数学描述未进行全量审核；参考资料和历史视频的未归类候选不纳入这 661 条。A-Level 的 P1 / P2 / P3 / Mechanics / Statistics 1 / Statistics 2 已建考纲对应知识点占位，但均须教学与数学复核；仍可继续扩展奥数与研究专题；新增并非覆盖原数据。

## 2. 信息架构

- **首页**：仅保留“按知识点”与“按学段/年级”两条主要入口；左上角示例看板、右上角数据仪表盘独立打开。
- **知识库**：全文标题/关联词/ID 搜索、学段/年级/领域/发布状态筛选；静态链接支持直接访问。
- **学段 → 年级 → 专题 → 知识点**：教材纵向路线；**领域 → 年级 → 专题 → 知识点**：交叉筛选独立页面，仅显示当前领域的年级知识点。
- **知识点页面**：原始描述、公式、关联词、前置和后继关系、来源版本、独立的已审核笔记版本。未知关系显示未建立，不假设没有先修知识。
- **笔记下载**：每张 PNG 单独下载；所有 PNG 的预构建 ZIP；可阅读的 Skill HTML。无成品不展示下载链接。
- **建设仪表盘**：实时构建时从清单统计知识点、线上可用覆盖率、变体、PNG、草稿/审核中、各学段/年级/领域和依赖覆盖。示例独立统计；无访问量、用户画像或虚构下载数。

所有页面是静态 HTML、原生 CSS/JS，无服务器、数据库或外部 CDN 依赖。项目子路径可用，响应式布局，键盘导航，HTML 直接链接。

## 3. 仓库结构

```text
math-notes/
├── .pi/skills/math-note-design/       # 唯一指定的 Pi 创作流程
├── .claude/skills/math-note-design/   # 原有兼容镜像，不改动
├── data/
│   ├── taxonomy.json                # 学段与领域注册表
│   ├── import-report.json            # 初次迁移快照，不是实时统计
│   ├── topics/                       # 唯一权威知识点 JSONL
│   │   ├── primary/g01.jsonl … g06.jsonl
│   │   ├── primary/olympiad.jsonl
│   │   ├── junior/g06.jsonl … g09.jsonl
│   │   ├── senior/g10.jsonl … g12.jsonl
│   │   ├── senior/a-level.jsonl
│   │   ├── */exploration.jsonl
│   │   └── */supplement.jsonl        # 含跨学段新的综合实践专题
│   └── views/
│       ├── by-grade/                 # 自动生成 CSV
│       └── by-domain/                # 自动生成 JSONL + CSV
├── schemas/
│   ├── topic.schema.json
│   └── publication.schema.json
├── notes/<stage>/<track>/<unit>/<topic-id>/<language>/<platform>/       # 一次只生产一个指定知识点
│   ├── publication.json
│   ├── content.json                  # Skill 原始输入
│   ├── note.html                     # Skill 自包含 HTML
│   ├── review.md                    # 数学、视觉审核证据
│   └── png/
│       ├── manifest.json              # Skill export.py 输出
│       └── card-01.png …
├── tools/catalog.py                  # 结构、引用、DAG、视图校验
├── tools/build_site.py               # 构建全部页面、真实 ZIP 和统计
├── site/                             # 独立网站 UI，不侵入 Skill 设计
├── tests/                            # 数据/资产/链接与浏览器验收
├── .github/workflows/pages.yml
├── AGENTS.md
└── _site/                            # 构建目录，不提交
```

稳定 URL：`topics/<ID>/index.html`；领域：`domains/<domain>/index.html`；领域 × 年级：`domains/<domain>/<stage>/<track>/index.html`；专题路径由课程体系、学期、章节与专题名称的哈希生成。PNG 及 ZIP 在 `downloads/<ID>/<variant>/`。ID 一旦使用不得修改或复用；专题改名可能改变专题路由，正式变更时保留重定向。

## 4. 知识点 Schema v2 与增量扩展

权威 JSONL 每行是一条记录，UTF-8。CSV 采用 UTF-8 BOM，数组和嵌套对象以 JSON 字符串编码。领域和年级 CSV 为派生视图，禁止手工同时维护。

| 字段 | 含义 |
| --- | --- |
| id, title, title_en | 稳定 ID 与中英标题 |
| stage, grade, term, chapter, unit, kind | 原始课程定位与专题体系 |
| domain, classification_status | 主领域及分类审核状态；初始归类均为 proposed |
| description, formulas, aliases, related_terms | 原始内容或明确标注的编辑提纲与关联词 |
| prerequisite_ids, successor_ids | 明确录入的前置/后继 ID；双向一致、无环 |
| prerequisite_candidates | 原文关联词精确匹配候选；不能当作已验证依赖 |
| related_topic_ids | 同名或跨专题关联，不代表先修 |
| dependency_status | unreviewed / editorial_proposal / reviewed |
| source | 仓库或来源机构、固定 commit（外部课标为 null）、路径、行号、URL、来源类型与状态；编辑提纲保留 original_description |
| math_review_status | 原始知识内容审核状态 |
| notes_status | 初始目录固定 pending；实际生产状态从独立 publication 清单派生 |

初次迁移记录了 28 条编辑性依赖建议与 73 条待审候选；第一轮复核新增 36 条编辑建议（当时合计 64 条）；后续 P0 和 9709 深度审查另有增量，当前以权威 JSONL 和 DAG 导出为准，不是完整的教育知识图谱。前置为空表示未知或未补充，而非零先修要求。领域分类基于标题与章节规则，需随笔记创作审阅修正；保留相关但语义不同的教材条目。

追加流程：
1. 在对应 `data/topics/<stage>/<grade-or-track>.jsonl` 末尾追加唯一新 ID。原 ID 保留，纠错以 Git 历史记录；来源填写真实固定版本与路径。
2. 若新增前置，在目标记录增加 prerequisite，同时在前置记录增加 successor；不允许自环、悬空引用或依赖环。未知的关系不要猜填。
3. 如需新领域，先修改 taxonomy 与契约，保持稳定机器键。
4. 运行下列命令更新派生索引、构建并测试；提交 JSONL 和生成的 views。

```bash
python tools/catalog.py --write-views
python tools/scaffold.py --write
python tools/catalog.py
python tools/scaffold.py
python tools/build_site.py
python -m unittest discover -s tests -v
python -m http.server 8000 --directory _site
```

打开 http://localhost:8000/。不需要 npm；Python 3.12 建议用于完整构建。浏览器回归额外安装 Playwright 与 Chromium：`pip install playwright && python -m playwright install chromium`，然后 `python tests/browser_smoke.py`。

## 5. 单个 Math Notes 生产规范

不要根据目录批量生成笔记。先选择一个 ID，检查原始教材定位、数学条件、已有版本、先修知识与关联；按 [AGENTS.md](AGENTS.md) 和 Skill 执行。默认小红书/中文，规划中文/英文 × 小红书/抖音/微信六个独立版本，按需逐个制作，不复制发布计数。

例：目标目录 `notes/senior/g11/s1-c08-平面向量的坐标表示/SEN-G11-S1-C08-003/zh-CN/xiaohongshu/`（示范路径，不表示实际已生成）。

```bash
SKILL=.pi/skills/math-note-design
DEST='notes/senior/g11/s1-c08-平面向量的坐标表示/SEN-G11-S1-C08-003/zh-CN/xiaohongshu'
# 先按 Skill 内容契约创作 DEST/content.json，独立验证数学后执行
python "$SKILL/scripts/communication.py" "$DEST/content.json"
python "$SKILL/scripts/build.py" "$DEST/content.json" --out "$DEST/note.html"
python "$SKILL/scripts/export.py" "$DEST/note.html" --out "$DEST/png"
# 人工/编辑审核每张 PNG，写 review.md 与 publication.json
python tools/catalog.py
python tools/build_site.py
python -m unittest discover -s tests -v
```

如尚未安装 Skill 导出依赖：`pip install -r .pi/skills/math-note-design/requirements.txt`，再安装 Chromium。Skill 源自 [math-notes-design-skill 上游 v4.0.0](https://github.com/1998x-stack/math-notes-design-skill/tree/v4.0.0)，固定来源 commit `5aa198bfee63280cacee58fe7d8bfc16335d9d44`，本仓库将双镜像同步扩展到 v4.1.0，增加中性微信页脚，不修改原有示例作品。

出版清单：[publication schema](schemas/publication.schema.json)。编辑审核状态 draft → reviewing → published 与网站上线独立。任何版本只要有完整 content.json、note.html、PNG manifest，且通过平台语言、PASS manifest、PNG 顺序/尺寸/SHA256 校验，就在 main 的 Pages 构建中自动提供 HTML、PNG 与 ZIP；缺少成品的槽位不发布。标为 published 的编辑审核记录仍必须满足原有数学与视觉 pass、审核证据及日期约束。自动上线不改写源清单或审核证据，未审核成品明确标注。仪表盘区分线上可用与编辑审核通过数量，部署后核验真实 HTTP 路径。

## 6. GitHub Pages 与质量门禁

本仓库使用 GitHub Actions 构建 `_site`，在 PR 上执行数据校验、完整静态构建、单元测试和浏览器烟测；main 推送时同样通过后尝试 Pages 发布。首次需要在 [Settings → Pages](https://github.com/1998x-stack/math-notes/settings/pages) 选择 **GitHub Actions** 作为 Source，并检查 Pages 权限。PR 不自动部署到正式地址。

验证顺序：数据契约 → 依赖 DAG → 视图一致性 → 构建 → 所有内部链接/PNG/ZIP → Chromium 桌面/手机烟测 → 发布。通过 CI 也不能替代每份笔记的数学与视觉审核。若 Pages 未启用或发布失败，必须记录真实日志，不宣称网站上线。

## 7. 长期维护

初始 661 条是起点而非终点。每个知识点可包含多个独立平台/语言/教学模式版本；统一复用 ID，允许增量添加、关系修正和旧版本追溯。不要把历史 Skill 示例视为正式产出。详细创作与提交规则见 AGENTS.md。 

## 8. 六版本选择与物理目录

每个知识点固定两个语言槽位 `zh-CN`、`en`（英文作品可用 en 或 en-GB），每个语言下有 `xiaohongshu`、`douyin`、`wechat`。默认中文/小红书。可通过 `?language=en&platform=wechat` 直接打开所选版本；无成品时明确显示待制作，不回退到别的平台或语言。发布清单 variant 统一 `xhs-zh-cn` / `xhs-en` / `douyin-zh-cn` / `douyin-en` / `wechat-zh-cn` / `wechat-en`；每槽位只允许一个活动版本。微信页脚使用 `.pi/skills/math-note-design/assets/profiles.json` 中的所有者提供身份：微信 · 上海初高中数学直通车 · ID: emptyandbetter；不暗示已验证公众号或视频号。所有 PNG 保持原 Skill 的 3:4 设计默认，非平台上传规格承诺。

物理目录采用学段→课程/年级→专题→稳定 ID→语言→平台；学科领域通过 data/views/by-domain 及网站索引导航，避免因分类纠错移动作品。专题名称若改变，需显式迁移文件，稳定 ID 和发布 URL 不变。1138 个知识点目录 × 6 槽位 = 6,828 个规划槽位，.gitkeep 和 README 不计入草稿或发布数。`python tools/scaffold.py --write` 支持后续增量创建，生成网站 `data/note-paths.json` 可供自动任务查找物理目录。

新增课标参考记录 source.commit=null，source.kind=editorial_syllabus_extension，链接真实标准；原始 Git 来源保持固定 commit。此类记录是编辑规划而非逐条官方课标映射，完整课标覆盖尚未验证。A-Level P1、P2、P3、Mechanics、S1、S2 的教学条目已建立（共 180 条），但考纲细则、先修关系及数学内容仍在待审核清单中。

### 奥数提纲与版本验收

1,138 条目录现均有描述或编辑提纲；其中 106 条为补写的奥数教学提纲、累计 477 条为编辑增补的知识点，均待逐条数学审核，不代表原仓库存在对应动画或当前已出版。正式笔记生成时应独立验证公式、补充示例、教学目标、条件及反例。`data/review-report.json` 保存来源缺口、分类修正及扩充数量。新增的六版本浏览/下载集成测试使用 Skill 实际渲染的中英文样例生成临时 PNG 与 ZIP，检查各选项对应资产，测试完成后删除临时文件，不计为正式笔记。

## 9. 简洁首页与 HTML 阅读器

首页只保留两个主要跳转区域：**按知识点浏览**（打开全库搜索、领域和关系资料）与**按学段/年级**（小学、初中、高中、A-Level、小学奥数、跨学段探索；进入后再按实际年级/模块选择）。左上角“示例看板”与右上角“数据仪表盘”在新标签页独立打开，中央 Math Notes 标识返回首页。原有目录与稳定知识点 URL 不变。

示例及通过发布校验的 Math Notes HTML 在网站的 downloads 下各 note.html 中启用阅读模式：**左/右翻页按钮、键盘方向键、Home/End、手机横向滑动**；阅读页通过 ?page=2 定位卡片，按可视区域宽高等比例缩放 1080×1440 的 3:4 页面，以适配常见手机与桌面窗口。访问链接仍是 note.html；原始 Skill 渲染 HTML、数学 MathML/SVG、PNG 校验、ZIP 顺序与出版状态不被覆盖。禁用 JavaScript 时回退为原始纵向卡片布局。

## 10. 2026-12-03 课程标准复核与增量知识层级

本次基于 [教育部义务教育数学课程标准（2022年版）](https://www.moe.gov.cn/srcsite/A26/s8001/202204/t20220420_619921.html)、[上海市教委 2026 年秋季中小学教学用书目录](https://edu.sh.gov.cn/xxgk2_zdgz_jcjy_04/20260810/339e915d906842caaf98736d562df96a.html)、[普通高中数学课标 2020 年修订版](https://www.moe.gov.cn/srcsite/A26/s8001/202006/t20200603_462199.html)和 [Cambridge 9709 2026–2027 考纲](https://www.cambridgeinternational.org/Images/697427-2026-2027-syllabus.pdf)建立课程范围参考。**2025 年高中数学课标日常修订版已出现，本站尚未完成逐条对照更新**，不得将 2020 年引用解释为最新版本认证。

新建 `data/topics/cross-level/supplement.jsonl`，并增补小学 24、初中 24、高中 24、跨学段 10 条主题。每条包含中文/英文标题、独立说明、公式或可操作的数量关系、相关术语和来源，分别形成 `notes/<stage>/supplement/<unit>/<ID>/zh-CN|en/<platform>/` 结构。三大平台为小红书、抖音、微信；占位文件不等于已出版作品。所有新增记录的 `grade`、`term`、`chapter` 为 null，明确是跨教材版本的**编辑候选**。

2026 年上海教材目录反映“五·四学制”等本地课程安排；已有小学六年级与初中六年级条目分别保留其来源历史，不凭同名自动去重或合并，也**不将小学六年级机械归入上海 5+4 学制**。在完成教材版本映射前，应按 `stage` / `kind` / 原始固定来源区分同名知识点。

A-Level P1/P2/P3/M1/S1/S2 共 143 条的 `formulas` 与 `related_terms` 现均非空，公式为便于后续教学核验的**编辑参考**，未独立完成全部证明、适用条件验证、考题范围复核或发布审核。参见 [本次研究记录](data/research/2026-12-03/README.md)、[更新后的审查汇总](data/review-report.json)与 [继续处理清单](data/review-backlog.json)。保留 `data/import-report.json` 的原始 661 条历史快照。

### 第二轮知识目录深化（2026-12-03）

在 934 条历史快照基础上新增 22 条（小学、初中、高中、跨学段各 4 条；Cambridge 9709 新增 6 条），并修正 6 条存量 A-Level 的公式或范围说明。该轮结束时总计 956 条、5,736 个六版本规划槽位；新增记录仍待独立审核。查阅 [本轮审查与来源](data/research/2026-12-03-round-2/README.md) 和 [结构化审查结果](data/research/2026-12-03-round-2/audit.json)。既有 ID、原始导入报告、笔记路径及平台配置保持不变。9231 和 Edexcel 是独立课程，不并入 9709。

## Cambridge 9709 深度补充（2026-12-03）

该轮结束时 A-Level 180 条（原始审查基线 143；并行 main 已扩至 149；本轮净增 31），全库 987 条（原始导入 661 + 编辑增补 326）；六版本规划槽位 5922 个。模块总数：P1 39、M1 23、P2 25、P3 43、S1 24、S2 26。12 条进一步公式/范围修订，37 条待审先修边。来源、修订原因、ID 冲突处理及六模块新增索引见 [9709 深度审查](data/research/2026-12-03/a-level-9709/README.md)。保持历史快照、既有 ID 和路径；未生成本轮新笔记，不改其他学段权威数据。

### P0 教材映射、公式条件与先修图谱

新增 `data/curricula/shanghai-2026.json`：登记上海五四学制18册及高中7册，保留二级目录证据、候选规则和缺口，**不等同2026逐册逐页核定**。直接修正18个存量条目，并追加68条具有理由的编辑先修边。运行 `python tools/p0_audit.py --output _p0_audit`，导出全库教材候选、逐公式审查队列、显式DAG及独立候选关系、反例证据与统计。详见 [P0审查记录](data/research/p0-2026-12-03/README.md)。未全面人工审核的公式、依赖和教材定位不标记 reviewed。

### 初中专项扩充与整合（2026-12-03）

净增45条初中双语编辑补充知识点、270个版本槽位，当前初中284条（200正式、81补充、3探索）；保留主分支已分配ID，冲突ID 033–036 迁移至 078–081。保留 P0 公式证据。详见 [专项审查](data/research/2026-12-03/junior-depth-audit.md) 和 [整合记录](data/research/2026-12-03/junior-merge-reconciliation.json)。全部新增仍待独立数学审核。

### 小学专项扩充与整合（2026-12-03）

净增43条小学编辑补充知识点与258个版本槽位，修正28条已有记录；冲突ID 036–039 迁移至079–082，保留主分支原ID。详见 [专项审查](data/research/primary-depth-2026-12-03/README.md) 和 [整合记录](data/research/primary-depth-2026-12-03/merge-reconciliation.json)。新增条目仍待独立数学审核。

### 高中专项扩充与整合（2026-12-03）

净增63条高中编辑补充知识点与378个版本槽位，保留33项定向修订与17项存量补充提纲完善中适用的改进；7条与 P0 重叠的数学条件以已记录反例和完整边界的主分支版本为准。冲突ID 060–063 迁移至123–126。详见 [专项审查](data/research/2026-12-03/senior-depth-review.md) 和 [整合记录](data/research/2026-12-03/senior-merge-reconciliation.json)。新增条目仍待独立数学审核。

### 全库整合质量复核（2026-12-03）

全库1138条权威记录完成结构与字段完整性复核，176条得到定向完善；公式或性质参考2459项，原106个空参考与165个空术语字段补齐。保留169条先修边、所有来源及稳定ID；该轮结束时尚缺522条历史课程英文标题（随后已补齐）；逐条独立数学审核仍待完成。运行 `python tools/catalog_quality.py` 查看当前缺口；[审查记录](data/research/unified-2026-12-03/README.md)。

### 全库双语标题与模型边界（2026-12-03）

补齐522个历史课程英文标题（小学211、初中200、高中111），全库1138条现均有中英文标题、描述、公式或性质参考及关联术语。校正小学找次品的偏差方向假设、电话通知的时间起点及人数口径；保留全部稳定ID、来源、路径和审核状态。详见 [双语审查与反例](data/research/unified-2026-12-03/bilingual-audit.json)。完整字段不等同数学独立审核或笔记出版。


## 数学公式声明库（增量语义迁移）

[data/formulas/](data/formulas/) 与权威知识点并列，源字符串保持不变。每条公式有来源定位与文本哈希；明确纯数字关系自动精确验证，人工确认恒等式复用 Skill CAS，未确认语义保留待审。执行 `python scripts/formulas/compile_registry.py --write` 生成逐学段记录及汇总，`--check` 检查漂移。详情见[公式声明契约](data/formulas/README.md)。

### 生产状态与线上验收

仪表盘区分已生产知识点、六版本齐全知识点、自动资产校验、编辑审核、上线及已登记 BLOCKED。BLOCKED 来源为 `data/production-blocked.json` 的可追溯快照，不假装能读取本地 SQLite；六版本齐全时自动移除相应阻塞。用 `python -m scripts.export_blocked` 从本地生产队列更新快照并提交。部署后的 CI 对每个可用版本的 HTML、PNG、ZIP、manifest 和知识点入口逐一校验 HTTP 200 与 SHA-256。
