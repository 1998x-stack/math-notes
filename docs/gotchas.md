# GOTCHAS · math-notes note 生产踩坑沉淀

**追加规则（写之前先读）**

- 本文件只追加，不覆盖；新条目追加到对应小节的末尾，并在「索引」加一行。
- 每条必须包含：**症状 / 根因 / 判定规则（尽量可机器判定）/ 证据（文件或页号）/ 处置**。
- 没有证据的推断必须标注 `(推断)`；禁止把推断写成实测。
- 时间统一 UTC。样本来源要写清是「本轮队列快照」还是「历史批次」。

## 索引

共 59 条 · 按小节排序（00 门禁机制 / 10 失败面总览 / 20 版式 / 30 双语 / 40 图文 / 50 超纲 / 60 状态与 Git / 70 失败面逐条证据 / 80 正样本实测规则 / 85 勘误与证据方法 / 90 待验证）

| 编号 | 条目 | 小节 |
|---|---|---|
| G-001 | 门禁是「整包单 verdict」，一页一条 P1 就整包不放行 | 00 |
| G-002 | repair_rounds=8 是固定轮数，不按收敛判定 | 00 |
| G-003 | max_output_tokens=32768，整包重写会被截断 | 00 |
| G-004 | 「repair budget exhausted」≠ 资产缺失 | 00 |
| G-007 | `block child overflow: P/H2` 只能改内容，不能改门禁 | 20 |
| G-008 | map / derivation 是溢出高发版式 | 20 |
| G-009 | zh/en 丢限定词是最主流失败模式 | 30 |
| G-010 | 「倍 / 角 / big-small」直译会改变数学含义 | 30 |
| G-011 | figure 里引用字母必须 label:true | 40 |
| G-012 | 角度必须离 90° 足够远才能目测 | 40 |
| G-014 | 跨页自相矛盾是 P0，必须人工定稿 | 40 |
| G-013 | 小学低年级引入形式化属性/术语＝超纲 | 50 |
| G-005 | 「existing unpromoted assets without matched seal」是保护，不是失败 | 60 |
| G-006 | 队列绑分支，迁移后旧 branch 变纯标记点 | 60 |
| G-015 | workspace 测试失败常是 `_site` 过期 | 60 |
| G-016 | 门禁是**串行队列**，且每轮 feedback 只带「最后一道」→ 大部分主题从未被数学评审 | 70 |
| G-017 | 11/14 个草稿的版式缺陷**从未出现在任何 feedback 里** | 70 |
| G-018 | 【硬约束】"图 + 2 个 block"的页面**必然溢出，修剪文字救不回来** | 70 |
| G-019 | 换 layout **不是**容量旋钮 | 70 |
| G-020 | 英文预算只多 25，但英文实际行数是中文的 1.5–2 倍 → en 系统性超限 | 70 |
| G-021 | 【门禁自相矛盾 1】`numeric_tokens` 顺序敏感 vs 英文语序 —— 某些主题数学上无解 | 70 |
| G-022 | 【门禁自相矛盾 2】`numeric_tokens` 把 `5-minute` 的连字符当成减号 | 70 |
| G-023 | 数学评审在**摆动**：issue 数不单调下降 | 70 |
| G-024 | `round=9` 只说明预算用尽，不说明"接近通过" | 70 |
| G-025 | 复现门禁必须用 `scripts/.venv/bin/python` | 70 |
| G-026 | patch 只能改**已有字段**，不能新增 block/card | 70 |
| G-027 | 这 4 个主题**一行可收口**（已实测到确定性门禁全绿） | 70 |
| G-028 | 其余 9 个**必须拆卡**，"改字"结构性无效 | 70 |
| G-029 | P0 不是瓶颈，但现存 1 个必须人工定稿 | 70 |
| G-030 | H1 占 2 行是溢出的**一阶触发**，不是小误差 | 70 |
| G-031 | schema 也有硬上限：en `goal` ≤120 字符 | 70 |
| G-032 | 验收纪律：只有 `replay.py` 四道确定性门禁全绿才算"修好" | 70 |
| G-033 | 内容层可修 vs 机制层需授权（分界线） | 70 |
| G-040 | 结构不变量（6 条硬规则） | 80 |
| G-041 | 容量预算总表（按 layout，en 是绑定约束） | 80 |
| G-042 | 标题行数是硬门禁，字符数不能代替宽度 | 80 |
| G-043 | `block.title` 是 2–4 字标签，不是句子 | 80 |
| G-044 | 内容超预算就拆页，绝不缩字号 | 80 |
| G-045 | 中文定稿就要按 ×2.5 预留英文长度 | 80 |
| G-046 | 图不是必需品；practice 页一律不放图 | 80 |
| G-047 | `figure_scene` 的 bounds 与高度惯例 | 80 |
| G-048 | 不引入图上没有的记号 | 80 |
| G-049 | 图的参数与算式必须一一对应 | 80 |
| G-050 | practice 页不得泄露答案（4 条子规则） | 80 |
| G-051 | answer 页的 takeaway 必须写"为什么成立" | 80 |
| G-052 | 【高价值】zh/en 的数字与算符必须同字段、逐个、同序出现 | 80 |
| G-053 | 带圈数字 ①②③ 会被 NFKC 折叠 | 80 |
| G-054 | en 可见文本不得出现汉字 | 80 |
| G-055 | 条件词一个都不能丢 | 80 |
| G-056 | 不得把「可以」写成「必须」 | 80 |
| G-057 | 术语一册之内一致 | 80 |
| G-058 | 估算题必须声明前提 | 80 |
| G-059 | 概念定义不得删减完整条件 | 80 |
| G-060 | `recap` 只复述，不引入新断言 | 80 |
| G-061 | 三个度量字段没有信息量，别拿它们做判断 | 80 |
| G-062 | "VISUAL_SKIPPED" 的完成不等于视觉通过 | 80 |
| G-063 | 【勘误 G-007】内容门禁其实有**两道**，`block child overflow` 只是第二道 | 85 |
| G-064 | 【勘误 G-008】溢出与版式类型无关，取决于「加权字数 × 英语膨胀」 | 85 |
| G-065 | 一个主题到底卡在哪道门禁：三分钟自查流程 | 85 |

---

## 00 · 流水线门禁机制（决定所有坑的形状）

### G-001 门禁是「整包单 verdict」，一页一条 P1 就整包不放行

- **症状**：某个主题反复修补，每轮只解决 1–2 页，最后 8 轮耗尽。
- **根因**：`scripts/workflow.py` 中 `review_math` 对 6 个 edition（zh-CN/en × xiaohongshu/douyin/wechat）、全部页给出**一个** `verdict`；`needs_fix` 即整包重新生成，不按页做增量修复。
- **判定规则**：任一页任一语言出现 P0/P1 → 整包重跑一轮。
- **证据**：`scripts/state/bundle-v2/work/<KEY>/<fingerprint>/math-review.json`（`verdict` + `issues[]` 含 `page`/`severity`）。
- **处置**：修的时候要「一次改动能同时关掉多条 issue」；优先改跨语言共享的事实性错误，而不是逐条追文案。

### G-002 repair_rounds=8 是固定轮数，不按收敛判定

- **症状**：所有失败主题都精确停在 `round=9`。
- **根因**：`scripts/config/default.json: repair_rounds: 8`，`workflow.execute` 计数到上限直接 `raise Blocked("repair budget exhausted")`，不检查 issue 数是否单调下降。
- **判定规则**：`checkpoint.json.round == 9` 且 `status=BLOCKED` → 属于预算耗尽类。
- **处置**：这类主题不要盲 `retry`（会再烧 8 轮）；先手工按 review 证据改 `ready/<variant>/content.json`，再验证。

### G-003 max_output_tokens=32768，整包重写会被截断

- **症状**：`calls.by_outcome.failed_length` 持续增长（本轮累计 6 次），该次生成作废重来。
- **根因**：6 个 edition 全量重写 + 推理，输出很容易超过 32k；`scripts/config/default.json: max_output_tokens: 32768`。
- **判定规则**：`usage-events.jsonl` 里 `outcome=failed_length`；或单次 `logs/generate-*.usage.json` 的 `output` 接近上限。
- **处置**：修补时只改受影响页/语言，避免整包重写；必要时拆成「先 zh 后 en」两次调用。

### G-004 「repair budget exhausted」≠ 资产缺失

- **症状**：看起来像"生成失败"。
- **真相**：`work/<KEY>/<fingerprint>/ready/<variant>/` 里 content.json、note.html、png/manifest.json、review.md 都在，草稿完整，只是没过门禁。
- **处置**：修复应从现有草稿增量改，不要 `retry --restart`（那会归档并丢弃草稿）。

---

## 10 · 失败面：本轮 13 个 repair-budget BLOCKED 的实测分类

> ⚠️ **本节是早期粗分类，已被 70 节取代（实测为 14 个主题、「最后失败门禁」分布：math 6 / communication 3 / parity 3 / render 1 / schema 1）。**
> 读本节时请以 70 节的 `最后门禁` 与 `草稿是否被评审` 两列为准；本节「纯语义、版式无错」的判断有 5 个被证伪。

快照：2026-12-04 06:49Z，队列 1138，已尝试 30（成 17 / 败 13），失败率 43%。
失败 ID 一览：

| 主题 | issues | 版式错 | 主因 |
|---|---|---|---|
| PRI-G01-S2-C06-001 | 5×P1 | 0 | 双语丢位置映射、`角/corner` 混用、超纲形式属性 |
| PRI-G01-S2-C06-003 | 2×P1 | 0 | 超纲术语「等腰直角三角形」、答案引用未标注字母 |
| PRI-G02-S1-C02-001 | 3×P1 | 1 | 未讲 `×` 读法、断言过强、`3 groups of 4` 写成 `4×3` |
| PRI-G02-S1-C02-002 | 1×P1 | 0 | 「6要多练」→"practise 6 more" 歧义 |
| PRI-G02-S1-C02-005 | 3×P1 | 0 | `倍` 译成 "repeated N times"、练习问句走形 |
| PRI-G02-S1-C04-001 | 2×P1 | 9 | 无 `∠AOB` 名称、en 丢「向不同方向」 |
| PRI-G02-S1-C04-002 | 4×P1 | 3 | 87.6° 目测不出、缺三角板图示、`∟` 未解释 |
| PRI-G02-S1-C04-003 | 0 | 2 | 纯版式溢出（数学已 pass） |
| PRI-G02-S1-C05-001 | 1×P1 | 4 | en 丢「地图上的左边却是西」 |
| PRI-G02-S2-C03-001 | 1×P1 | 0 | `1 big = 5 min` 的 big/small 未定义 |
| PRI-G02-S2-C03-002 | 2×P1 | 3 | 「分针不是5的倍数」字面反义、丢「刚过的」 |
| PRI-G02-S2-C05-002 | 2×P1 | 0 | en goal 语法错且丢「约」 |
| PRI-G02-S2-C06-001 | **1×P0** | 2 | 页 6 与页 3 关于对角线折叠自相矛盾 |

统计：**zh/en 语义不等价 11/13**；**版式溢出 7 个主题 / 22 处**；**图文不匹配 3 个**；**超纲或未定义 2 个**；**P0 1 个**。

不收敛的三个真实机制：G-001（整包单 verdict）、G-003（输出截断）、以及「修 A 页引入 B 页新 P1」（见 PRI-G01-S2-C06-001 页 5：改语法后又因「长宽不一样」判长方形而不严谨被重新打回）。

---

## 20 · 版式容量

> ⚠️ **本节的版式归因已被修正**：见 85 节 G-063/G-064（门禁有两道、溢出与 layout 无关）与 70 节 G-018–G-020（`.blocks` 残余高度账本、`blockH=42`、英文 ×1.5–2 膨胀）。
> G-007 仍然有效（不得改门禁、只能改内容），G-008 的「map/derivation 高发」不成立（`map` 本批 0 次使用）。

### G-007 `block child overflow: P/H2` 只能改内容，不能改门禁

- **症状**：`png/manifest.json` 的 `pages[].errors` 出现 `block child overflow: H2` / `block child overflow: P`，`status=FAIL`。
- **根因**：门禁在 `.pi/skills/math-note-design/scripts/audit.py`（`.claude/skills/...` 同源镜像），检查 `.block` 内子元素是否溢出父盒。
- **判定规则**：`manifest.status != "PASS"` 或任一 `pages[].errors` 非空 → 不放行。
- **处置红线**：**不得**修改 audit.py 或阈值来"过线"；只能缩短文案、拆卡、换 layout、减少同卡 block 数。Skill 两个镜像必须保持一致且不得为普通产出随意改。

### G-008 map / derivation 是溢出高发版式

- **症状**：同一主题其他版式无错，只有 `layout=map` 或 `derivation` 的页报溢出；`maxGap` 同时偏小（内容挤）或异常大（光学失衡告警）。
- **证据**：本轮 22 处溢出中，绝大多数落在含长 `P` 的 map/derivation 卡（例：PRI-G02-S1-C04-001 9 处，PRI-G02-S1-C05-001 4 处）。
- **处置**：这两类版式下把长段落拆成两个 block 或缩短到一句话；需要承载多行推导时改用容量更大的版面或拆成两页。

---

## 30 · 双语等价（zh/en）

### G-009 zh/en 丢限定词是最主流失败模式

- **症状**：英文侧读起来通顺，但数学条件被删掉，评审判 P1。
- **实例**：`向不同方向`（角的两边）、`刚过的`（分针读法）、`约`（1 克/硬币质量）、`地图上的左边却是西`、`左上/右上/左下/右下`、`才是直角`、`相同加数**才**用乘法`。
- **判定规则**：中文侧出现的限定词/必要条件，英文侧必须有对应成分；反之亦然。改了任一侧必须重读另一侧。
- **处置**：双语对照表化——每个必要条件都要在两边各有一句；宁可两边都变长也不删条件（若因此溢出，按 G-008 拆卡）。

### G-010 「倍 / 角 / big-small」直译会改变数学含义

- **症状**：`倍` → "repeated N times"；`角` → "corner"；`大格/小格` → "big/small"；结果数学上不等价或未定义。
- **判定规则**：术语首次出现必须给出本地定义（如「大格＝钟面每 5 分钟一格」）；小学数学术语不得用口语替代。
- **处置**：建立术语表（倍 = times as many as；角 = angle；大格 = big 5-minute mark），生成与审校共用。

---

## 40 · 图文一致

### G-011 figure 里引用字母必须 label:true

- **症状**：答案写 "B, C / A, D"，但 `figure_scene.objects` 全部 `label:false`，学生看不到字母。
- **判定规则**：正文/答案中出现任何点名（A/B/C/O…）→ 对应对象的 `label` 必须为 `true`。
- **证据**：PRI-G01-S2-C06-003（页 5）、PRI-G02-S1-C04-001（页 4 缺 `∠AOB`）。

### G-012 角度必须离 90° 足够远才能目测

- **症状**：用 87.6° 表示"非直角"，手机上看不出与直角的差别，教学无效。
- **判定规则**：用于对比的锐角建议 ≤75° 或钝角 ≥105°；直角对比图的差值需肉眼可辨。
- **证据**：PRI-G02-S1-C04-002（页 4）。

### G-014 跨页自相矛盾是 P0，必须人工定稿

- **症状**：页 6 说"对角线折不能重合"，页 3 又说正方形的对角线是对称轴。
- **处置**：P0 不进入自动修补循环；人工确认数学结论后一次性改，并检查整包其他页是否同源错误。

---

## 50 · 超纲与前置

### G-013 小学低年级引入形式化属性/术语＝超纲

- **实例**：Grade 1 出现「等腰直角三角形」；Grade 1 讲「对边相等、四个直角、正方形是特殊长方形」。
- **判定规则**：术语必须在本主题或更低年级已定义（查 `data/topics/**/*.jsonl` 的前置与年级），否则降为直观描述。
- **处置**：不要用成人的"严密"换低年级的可懂性；超纲判定以教材层级为准，不以数学正确性为准。

---

## 60 · 状态与 Git 操作坑

### G-005 「existing unpromoted assets without matched seal」是保护，不是失败

- **症状**：30 个主题一进队列就 BLOCKED，error 里列出 6 个 slot。
- **根因**：`scripts/sync.py: reconcile()` —— 输入 fingerprint 变了但磁盘上旧 slot 非空，为避免覆盖已有笔记资产而拒绝入队。
- **判定规则**：`error.startswith("existing unpromoted assets")` → 保护性拦截。
- **处置**：先 `inspect --topic <ID>` 判断既有资产完整性；要么补 seal 走合法完成，要么把旧资产归档到 `scripts/state/bundle-v2/archive/`（保留，不删除）后再 replan；**不得删除既有笔记资产**。

### G-006 队列绑分支，迁移后旧 branch 变纯标记点

- **症状**：本地残留分支看似有内容，实际 0 个独有 commit。
- **根因**：队列的 git 绑定在 `scripts/state/bundle-v2/git-branch.json`；2026-12-04 04:15Z 从 `refs/heads/analysis/pi-two-topic-20261203` 迁到 `refs/heads/main`，迁移记录见 `scripts/state/production/branch-migration-20261204.json`（含 `verified_same_commit`）。
- **判定规则**：`git rev-list --count <branch> --not main` 为 0 且 `merge-base --is-ancestor <branch> main` 通过 → 可安全 `git branch -d`。
- **处置**：迁移前的坐标只保留 SHA 记录即可，旧分支可删。

### G-015 workspace 测试失败常是 `_site` 过期

- **症状**：`tests/test_site.py::test_auto_publication_matches_complete_assets` 报 publication-status 字典不一致。
- **根因**：`_site` 是派生目录（gitignore，不入库），新笔记落地后未重新构建。
- **处置**：先跑 `python tools/build_site.py` 再跑测试；**不要改测试迁就**。基线：构建后 1138 topics / 222 variants，`unittest` 48 tests OK。

---

## 70 · 失败面补充：13(实为 14) 个 blocked 主题的实测证据

来源：`data/research/2026-12-04/blocked-13/`（README 441 行总报告、`topics/<KEY>.md` × 14、`patches/<KEY>.json` × 14 + `verification-log.txt` 实测日志、`harness/{verify,replay,render_nocomm,overflow}.py`、`evidence.json`、`raw/{sweep2.json,ov.txt}`）。
本节结论均为文件实测或源码核对，推翻/收窄了 10 节与 20 节的早期归因。

### G-016 门禁是**串行队列**，且每轮 feedback 只带「最后一道」→ 大部分主题从未被数学评审

- **实测**：`scripts/workflow.py` 的顺序是 `validate_bundle → communication_preflight → math_review → 六版渲染+浏览器审计 → 视觉`；前面任一不过，后面**不会发生**，且 `feedback` 只有一条。
- **后果**：13 个主题里 **7 个的当前草稿从未进入数学评审**（`reviews/review_math-*.json` 无对应 bundle 摘要缓存），它们 `math-review.json` 记录的是**更早草稿**的结论；13 个里只有 1 个（C04-003）曾经走到 render 门禁。
- **处置**：读 `final_gate` 判断"真正卡在哪"，不要拿旧的 `math-review.json` 当当前草稿的结论。

### G-017 11/14 个草稿的版式缺陷**从未出现在任何 feedback 里**

- **实测**：用流水线自带 Chromium 逐页实测，共 **87 条 `block child overflow`**、**7 条 `outside editorial frame`**、**2 条 `horizontal overflow: math`**。
- **根因**：render 门禁排在最后（G-016），而这些主题前 9 轮都耗在 schema/comm/math 上。
- **处置**：任何"只需改字"的判断都必须先跑 `harness/replay.py`，否则修完文字会在第 10 轮撞上从未见过的版式门禁，而预算已用尽。

### G-018 【硬约束】"图 + 2 个 block"的页面**必然溢出，修剪文字救不回来**

- **实测账本**（1080×1440，`.content` 内容框 1200.5px）：布局是 `H1(auto) + lead(auto) + figure(fixed) + .blocks(残余) + takeaway(auto) + 4×26 gap + 64 padding`，**`.blocks` 拿残余高度**；而一个块（H2 + P，各 1 行）最少需 **≈131.6px**（H2 63.4 + P 68.2），P 每多一行 +68.2。
- **实测容器高度**：`blockH=42`（网格最小轨道，即已塌陷）出现 **26 次**；其余 73/44/69.7/94.2/114.9/55.2/57.2/79.9/147.5…
- **判定规则**：内页同时含 `figure`（svg ≈430px）与 2 个 block → 必 FAIL。本批 6 个主题中招（C05-001 p3、C03-001 p4/p6、C05-002 p3、C06-003 p3/p5、C04-001 p6、C04-002 p3）。
- **处置**：只能拆卡/删块（把 2 块拆到两页），不要试图压缩文字或改字号。

### G-019 换 layout **不是**容量旋钮

- **实测**：对 C06-001 p2 分别试 `concept / methods / summary / derivation / visual / map` 六种 layout，`.block` 行高仍取残余值，manifest 报错完全相同（`block child overflow: P`）。
- **处置**：G-064 的"与版式无关"在这里得到直接验证；不要靠换 layout 解决溢出。

### G-020 英文预算只多 25，但英文实际行数是中文的 1.5–2 倍 → en 系统性超限

- **实测四例**（加权值/预算）：C06-001 p2 `92.8/110` vs en `139.2/135`（+4.2）；C02-002 p1 `72.2/80` vs `107.6/105`（+2.6）；C03-001 p3 `85.3/110` vs `148.0/135`（+13.0）；C03-002 p3 `79.0/110` vs `148.5/135`（+13.5）。
- **处置**：把 en 预算当"硬天花板"写进生成约束（G-041 的 en 列），zh 定稿时按 G-045 留 ×2.5 余量。

### G-021 【门禁自相矛盾 1】`numeric_tokens` 顺序敏感 vs 英文语序 —— 某些主题数学上无解

- **实测**（C02-005）：
  - zh `"15是5的3倍。"` → token 序列内 `5` 在 `3` 前；
  - en `"15 is 3 times as many as 5."` → parity **FAIL**（`expected […5,3]` vs `actual […3,5]`）；
  - en `"15 is 5 times 3."` → parity **OK**，但这正是数学评审 rev4/rev5 明令禁止的倒装。
- **结论**：**评审要的英文与 parity 允许的英文没有交集**。属机制缺陷，需 owner 裁定（多重集比较或放宽顺序）。
- **处置**：这类主题**不要**继续消耗修复预算，直接上报裁定。

### G-022 【门禁自相矛盾 2】`numeric_tokens` 把 `5-minute` 的连字符当成减号

- **实测**（C03-002）：en 复合形容词 `5-minute` 被判成两个 token `5`、`-`，与 zh 侧无法对齐。
- **处置**：en 文案暂时避免用连字符复合形容词；根治需改 `scripts/bundle.py:numeric_tokens`（机制层，需授权）。

### G-023 数学评审在**摆动**：issue 数不单调下降

- **实测**：76 次数学评审中 **7 个主题出现 pass↔needs_fix 翻转，共 18 次**。issue 条数序列例：
  `C04-001 [2,2,0,5,4,1,0,3,2]`（降到 0 又涨回 5）、`C02-005 [2,4,1,4,4,4,5,3]`、`C04-003 [1,0,3,1,3,4,0]`。
- **根因**：修 A 页改动会牵动 B 页，且评审对同一草稿不同版本的口径不稳定；被搁置的老问题会重新浮出。
- **处置**：把"上一轮 issue 是否已解决"当验收项；同一草稿连续 2 次评审结论不一致时，人工裁定而不是继续烧轮次。

### G-024 `round=9` 只说明预算用尽，不说明"接近通过"

- **实测**：`checkpoint.json` 只保留**最后一份草稿 + 最后一道门禁反馈**；`round` 单调加 1，与接近程度无关。
- **处置**：不要用 round 判断"再跑一轮就好"。

### G-025 复现门禁必须用 `scripts/.venv/bin/python`

- **实测**：`lsof -p 47903` 显示 site-packages 是 `scripts/.venv/lib/python3.12/site-packages`（jsonschema 4.26 / Pillow / playwright 都在这里）；`/opt/homebrew/bin/python3.9|3.12` 缺 jsonschema/playwright。
- **另有 0.1 的坑**：`communication.py:weight()` 对 ASCII 逐字加 `0.55`，CPython 3.12 的 `sum()` 用补偿求和、3.9 不用 → 同一文本加权值差 0.1（C06-001 en p2 = 139.2 vs 139.1）。
- **处置**：一律用项目 venv 的 python，否则会得出"checkpoint 与现在不一致"的假结论。
  `scripts/.venv` 已于 2026-12-29 清理删除；现用 `~/.local/share/math-notes-repair/venv/bin/python`
  （playwright + jsonschema + Pillow + sympy 已装）。需要旧 venv 时重建：
  `python -m venv scripts/.venv && scripts/.venv/bin/pip install -r scripts/requirements.txt`。

### G-026 patch 只能改**已有字段**，不能新增 block/card

- **实测**：`patches/<KEY>.json` 是流水线原生格式（`{"op":"replace","path":"/lang/cards/N[/blocks/M]/field","value":…}`），必须落在 `scripts/bundle.py:resolve_generation` 允许的路径/字段上；`add` 也不能新增 block 或 card。
- **处置**：需要加块/加卡时必须改整份 deck（等于重写），不要指望 patch。

### G-027 这 4 个主题**一行可收口**（已实测到确定性门禁全绿）

| KEY | 改什么 | 实测要点 |
|---|---|---|
| PRI-G02-S1-C04-003 | en p2 标题 → `Right angle benchmark` | 21 字符是**唯一**能单行通过的值（其他 3 个候选仍 2 行 FAIL）；整份 manifest 5 页 `errors=[]` |
| PRI-G02-S1-C02-002 | en 封面块 → `Order: 2, 5, 4, 3, 6; practise the 6 table more.` | 104.9/105，余量 0.1；同时消掉 `practise 6 more` 歧义 |
| PRI-G02-S2-C07-001 | en cards[2]/[3] 两块文本 | 修 token 顺序 + 去掉多余的 `×`；parity OK |
| PRI-G02-S1-C02-001 | 见 `patches/PRI-G02-S1-C02-001.json` | 版式本来就 PASS，只差可 patch 的语义 |

### G-028 其余 9 个**必须拆卡**，"改字"结构性无效

- **依据**：G-018 的容量账本 + `patches/verification-log.txt`（这 9 个套用 patch 后 schema/parity/comm 全 OK，但 `layout zh/en` 仍 **FAIL**）。
- **处置**：把这 9 个主题的 `图+2块` 页拆成两页（或删 1 块），再重跑；不要继续在文字上迭代。

### G-029 P0 不是瓶颈，但现存 1 个必须人工定稿

- **实测**：历史上一共出现 8 次 P0（C06-003×2、C04-003、C04-002×2、C05-001、S2-C03-002×2、C02-005），后续轮次都被修掉；现存唯一 P0 是 `PRI-G02-S2-C06-001`（en p6 `A diagonal fold does not match.` 与 p3 冲突，几何已复核成立）。
- **处置**：P0 不进入自动循环，人工定稿后一次性改并检查同源页。

### G-030 H1 占 2 行是溢出的**一阶触发**，不是小误差

- **实测**：en p2 `concept` 的 H1 若占 2 行（+87.4px）就把 `.blocks` 挤到 83.2px（< 131.6）→ FAIL。
- **处置**：标题必须保证单行（G-042），这比压缩正文更省事。

### G-031 schema 也有硬上限：en `goal` ≤120 字符

- **实测**：C05-002 en goal 144 字符 → `final_gate: schema` 直接失败（还没进通信/数学门禁）。
- **处置**：goal 写成一句话（≤120 字符），别把教学设计塞进 goal。

### G-032 验收纪律：只有 `replay.py` 四道确定性门禁全绿才算"修好"

```bash
cd /Users/x/Desktop/codes/math-notes
scripts/.venv/bin/python data/research/2026-12-04/blocked-13/harness/replay.py <KEY> [patches/<KEY>.json]
# 期望输出：schema OK / parity OK / comm zh-CN,en PASS / layout <lang>: manifest PASS
```
- `replay.py` **不重放数学评审**（需模型调用）：数学结论只能引用 `reviews/` 真缓存或 `math-review.json`，没有缓存的主题标「当前草稿未知」，**不许推断**。

### G-033 内容层可修 vs 机制层需授权（分界线）

- 高杠杆的 4 条都在 `scripts/**` 或 `.pi/skills/**` 内，**普通产出任务禁止改**，必须 owner 拍板：
  1. render/浏览器审计前置，或每轮 feedback 同时携带全部确定性门禁错误（一次暴露 87 条溢出）；
  2. `.block` 容器按内容撑开，或在渲染前直接拒绝"图+2块"；
  3. `numeric_tokens` 对纯文本字段改成多重集比较（解 G-021/G-022）；
  4. 英文页预算 135 → 160（一次过 C02-002 / C06-001 / S2-C03-001）。
- 内容层（可做）：拆卡、改标题为单行、按 G-041/G-045 压字数、补齐双语条件词、修图文指称。

---

## 80 · 正样本实测规则（17 个通过主题）

来源：`data/research/2026-12-04/passed-17/`（README.md 实测报告、rules.md 可判定规则、metrics.json / capacity.json 机器可读统计、collect_metrics.py / measure_capacity.py 采样脚本）。
样本：17 个 `VISUAL_SKIPPED` 主题 × 6 edition = 102 variant / 624 页。标注 `[n=…]` = 支撑样本数，`[推算]` = 反推但未见样本探顶。

### G-040 结构不变量（6 条硬规则）

- **症状**：结构跑偏的主题即使文案正确也会被重排或返工。
- **实测规则** `[n=102/624]`：
  1. 一册 6±2 张卡（min 4 / max 10，中位 6）；第 1 页必须 `layout: cover` + `purpose: hook`。
  2. `purpose` 恰好各 1 个 `example` / `practice` / `answer`；`explain` 0–3 个；`recap` 0–3 个。
  3. `answer` 页必须紧跟 `practice` 页（`answer` 在 `i+1`），并共用 `question_id`。
  4. 每页必须有 `cue` + `takeaway`（cue 是 takeaway 的短标签）；每页 `blocks ≤ 2`，cover ≤ 1。
  5. `derivation` 恒 2 个 block；`comparison` 恒 2 个 block 且分别 `role: wrong` / `role: correct`；`practice` 页用 `layout: concept`。
  6. zh 与 en 的卡片数、layout 序列、purpose 序列逐项相同。
- **处置**：把这 6 条做成生成前的硬校验，不靠事后评审发现。

### G-041 容量预算总表（按 layout，en 是绑定约束）

- **症状**：溢出（G-007/G-008）与光学失衡几乎都源于超预算。
- **实测规则**（`[n=624]`，字符＝去空白可数字符，括号内 zh 汉字数 / en 字符数）：

  | layout | h1 标题 | block.title | 单 block 正文 | 每页正文合计 | lead | 每页正文行数 |
  |---|---|---|---|---|---|---|
  | cover | 9 / 15(1行)–20(2行) | 4 / 10 | 18 / 49 | 18 / 49 | 25 / 51 | ≤5 |
  | concept | 13(1行)–14(2行) / 21–26 | 5 / 20 | 62 / 108（≤3行） | 62 / 128 | 31 / 83 | ≤8 |
  | derivation | 14 / 18–22 | 5 / 15 | 23 / 56 | 36 / 85 | 22 / 51 | ≤9 |
  | summary | 8 / 18–22 | 5 / 21 | 84 / 130（≤4行） | 84 / 130 | 20 / 42 | ≤8 |
  | visual | 8 / 21–24 | 2 / 3 | 15 / 45 | 15 / 45 | 25 / 75 | ≤6 |
  | methods | 11 / 20–24 | 4 / 16 | 17 / 37 | 32 / 74 | 20 / 41 | ≤6 |

- **证据**：`passed-17/metrics.json`；`takeaway` 另有预算（concept ≤23/58、derivation ≤21/43、summary ≤24/46、visual ≤22/56、cover ≤16/78）。
- **处置**：超预算时按 G-044 拆页，不要压字号。注意 summary/comparison/cover 仍有 2.5–5.8 行 slack，表中数字是**下界不是上限**（探顶未做）。

### G-042 标题行数是硬门禁，字符数不能代替宽度

- **症状**：标题字数看起来不多却报错。
- **实测规则** `[n=624]`：内页最多 2 行、封面最多 2 行；student-feed 模式 >2.12 行即 `error`。数字与标点更窄（实测 14 字符的 derivation 标题仍只占 1 行）`[n=27]`。
- **处置**：靠行数（`headlineLines`）判断，不要靠字符数估算。

### G-043 `block.title` 是 2–4 字标签，不是句子

- **实测规则** `[n=456]`：中位 3 字、最大 5 汉字 / 21 字符，**全部 1 行**。
- **处置**：H2 只放标签（"口诀""看地图"），解释放 `text`；把它写长是溢出的常见起点。真实上限属 `[推算]`（约 19 汉字/行），未见探顶样本。

### G-044 内容超预算就拆页，绝不缩字号

- **实测规则**：字号在 student-feed 模式下写死；实例 `[n=1]`：PRI-G02-S1-C03-001 的 p8/p9 内容超载 → 拆成 3 页通过（该主题最终 10 页）。
- **处置**：拆页优先级高于精简数学条件（后者会触发 G-009）。

### G-045 中文定稿就要按 ×2.5 预留英文长度

- **实测规则** `[n=17]`：en 长度 = zh × 2.5（中位 2.50，最坏 4.11）。
- **处置**：zh 侧写到"看起来还有空"时就要停，否则 en 侧必然溢出；这条是双语主题溢出的根因级规则。

### G-046 图不是必需品；practice 页一律不放图

- **实测规则** `[n=624]`：只有 4/17 主题用图（8.7% 的卡片带图）；`practice` 页 0/102 带图。
- **处置**：默认不配图；只有"不看图就看不懂"的主题才画，practice 页永远不画（兼顾不泄露答案，见 G-050）。

### G-047 `figure_scene` 的 bounds 与高度惯例

- **实测规则** `[n=24]`：`bounds = [0, W, 0, H]`，`W` 4–8、`H` 3–3.6（扁视窗）；图高压到约 430px（可用高的 38%），visual 页 438–508px。
- **处置**：照此给 bounds，别用对称的 ±N 视窗（`[-3,3,-3,3]` 这类会浪费纵向空间）。

### G-048 不引入图上没有的记号

- **症状**：文字说 `∠AOB`，图只标了 A/O/B；或正文点名"中间的 O 是顶点"但图上没有角名。
- **判定规则**：正文出现的任何记号（角名、符号 `∟`、字母）必须在图上有对应图元或标注，否则 P1。
- **证据**：PRI-G02-S1-C04-001 p4（P1）；`∟` 符号未解释（C04-002 p2）。

### G-049 图的参数与算式必须一一对应

- **实测规则** `[n=12]`：改 `rows/columns` 就必须同步改除数与商（PRI-G02-S1-C02-003 p3/p4）。
- **处置**：图与算式同源生成，不要手改其中一侧。

### G-050 practice 页不得泄露答案（4 条子规则）

- **实测规则** `[n=60/72/102]`：
  1. 公式用 `?` 或 `□` 占位，或只写被操作数，**不得出现结果值**。
  2. title / lead / takeaway / block 文本里不得出现答案数字（自动比对 0 泄露）。
  3. `takeaway` 只给方法不给结果。
  4. `cue` 用固定词表（练习：独立试做 / 先试做 / 独立判断 / 暂停；答案：对答案 / 核对 / 对照检查）。

### G-051 answer 页的 takeaway 必须写"为什么成立"

- **实测规则** `[n=102]`：只写"等于几"会返工（PRI-G02-S1-C03-002 p4）；多条件校验要全部写出（例：`5×3+2=17，且 2<5，两项检查都通过`）。

### G-052 【高价值】zh/en 的数字与算符必须同字段、逐个、同序出现

- **症状**：英文读起来完美，门禁判失败。
- **判定规则** `[n=102，其中 4 个主题因此返工]`：zh 里出现的每个数字与算符（`= < > ≤ ≥ ≠ ± % × ÷`）必须在 en 的**同一字段**逐个同序出现，**不得增也不得删**。en 多写一个 `=`、多补一个 `3`、或用 `×` 替换中文「乘」，都会失败。
- **处置**：改 en 文案时把数字/算符当"不可动的骨架"，只改散文；同理 `MathML` 只翻译 `<mtext>`，`<mn>`/`<mo>` 两侧完全相同 `[n=102]`。

### G-053 带圈数字 ①②③ 会被 NFKC 折叠

- **症状**：中文用 `①②③`，英文用 `1,2,3`，token 数不等而判失败。
- **判定规则** `[n=1 返工，PRI-G02-S1-C06-001，已复现]`：NFKC 把 `①②③` 折成单 token `123`。改用 `1、2、3`。
- **处置**：中英两侧统一用普通数字加分隔符。

### G-054 en 可见文本不得出现汉字

- **实测规则** `[n=102]`：`audit.py` 硬检查；唯一例外是页脚品牌名（由 profiles 注入）。
- **处置**：翻译时把中文括注全部迁移成英文括注，不要保留"（大格）"这类残留。

### G-055 条件词一个都不能丢

- **实测规则** `[n=2 正样本 + 2 失败面]`：`可能/may`、`约/about`、`同样大小/same-size`、`中心或轴/centre or axis`、`向不同方向/in different directions`。
- **处置**：中英各写一遍"条件清单"，逐条打勾；这是 G-009 的可执行版本。

### G-056 不得把「可以」写成「必须」

- **症状**：中文"相同加数**才**用乘法"被读成充要条件。
- **判定规则**：避免「只有…才…」句式，用「…可以…」；必要性断言必须有教材依据。
- **证据**：PRI-G02-S1-C02-001 p1（P1）。

### G-057 术语一册之内一致

- **实测规则** `[n=17]`：角=angle、被除数=dividend、余数=remainder、进位=carrying、退位=borrowing、平移=translation、旋转=rotation。
- **注意**：`倍` 在本批 17 个正样本里 **0 次出现**，其英文写法（`times as many as` / `N times M`，不得 `repeated N times`）来自失败面评审意见，属 `[推断/失败面证据]`，不算正样本实测。

### G-058 估算题必须声明前提

- **实测规则** `[n=1 返工]`：不写「同样大小的苹果」，题目不适定。
- **处置**：凡是"约/大约/估"的题，先给可比条件。

### G-059 概念定义不得删减完整条件

- **实测规则** `[n=1 返工]`：旋转＝绕「固定中心**或轴**」，删掉任一条件即错；`斜折不重合，就不是对称轴` 不能压成 `斜折不重合`（P0 级别）。
- **处置**：定义句按教材原文保留全部限定成分，宁长不删（超长按 G-044 拆页）。

### G-060 `recap` 只复述，不引入新断言

- **实测规则** `[n=66 recap 页]`：recap 里出现前面没讲过的命题会被判"超纲/新断言"。

### G-061 三个度量字段没有信息量，别拿它们做判断

- **症状**：误以为 `headlinePx180` / `phoneBodyMin` / `maxGap` 能反映版面健康度。
- **实测规则** `[n=624]`：`headlinePx180` 与 `phoneBodyMin` 是常量；`maxGap` 除 cover/visual 外恒为 26。
- **处置**：判断容量用 G-041 的字符/行数预算与 `pages[].errors`；`maxGap` 只在 cover/visual 页有参考意义。

### G-062 "VISUAL_SKIPPED" 的完成不等于视觉通过

- **症状**：把 17 个已完成主题当成"视觉已验收"。
- **真相**：`visual=skip` 模式下 `review.visual=pending`，102/102 变体无视觉结论；`publication.json` 保持 `reviewing`。本批采样也只覆盖指定的 17 个（流水线在跑，实时计数会继续增长）。
- **处置**：视觉结论必须另行评审；不要把"跑完"写进任何 published 字段。

---

## 85 · 勘误与证据方法（覆盖 20 节原文，以本节为准）

### G-063 【勘误 G-007】内容门禁其实有**两道**，`block child overflow` 只是第二道

- **症状**：某个主题明明没报 DOM 溢出，却仍被 BLOCKED；或 review 面板说 "数学已 pass" 但主题不过。
- **实测规则**（源码核对，非推断）：
  - 第一道 = **`communication` 加权字数预算**，在 `.pi/skills/math-note-design/scripts/communication.py:28,32`：
    `limit = 80（首页） 或 min(170, stage.page_budget)（其余页）`，**英文 +25**；
    超限报错文案固定为 `"<page>: weighted text <w> exceeds <limit>; split, not shrink"`。
    另有一条 headline 扫描预算：`tw > 16（首页）/ 24（内页）`，英文 `22 / 30` → `headline exceeds scan budget`。
  - 各阶段 `page_budget`（`.pi/skills/math-note-design/assets/profiles.json`）：
    `primary=110`（→ en 内页 135）、`middle-school=145`（→ en 170）、`high-school=170`、`a-level=170`（→ en 195）。
  - 第二道 = `audit.py` 的 DOM 溢出（即 G-007 原文）。
- **证据**：`data/research/2026-12-04/blocked-13/evidence.json` 里 `PRI-G01-S2-C06-001` 的记录是
  `final_gate: "communication"`（edition `en`），报错 `2: weighted text 139.2 exceeds 135; split, not shrink`，
  同页 `budget: 135`、首页 `budget: 105` —— 与 primary 110+25 完全吻合。
- **处置**：修主题时**先**按 G-041 的字数预算过 communication，再谈 DOM 溢出；`workflow` 会把卡住的那道门禁写进 `final_gate`，先读它再动手，别猜。

### G-064 【勘误 G-008】溢出与版式类型无关，取决于「加权字数 × 英语膨胀」

- **症状**：以为只有 `map` / `derivation` 会溢出。
- **实测证明**：`concept`、`visual`、`derivation` 都会溢出，`map` 在本批 624 页里 **0 次使用**（见 G-040 第 9 条），所以"map 高发"这个结论没有样本支撑。
- **实测 `ovY`（竖向溢出 px）**，来源 `data/research/2026-12-04/blocked-13/raw/ov.txt`（自建渲染 harness 逐元素量 `blockH` vs `childH`）：

  | 主题 | 页 | layout | 元素 | ovY | blockH / childH |
  |---|---|---|---|---|---|
  | PRI-G01-S2-C06-003 | en p3 | derivation | P | **174.5** | 55.2 / 136.3 |
  | PRI-G02-S1-C04-001 | en p2 | visual | P | **143.5** | 86.2 / 136.3 |
  | PRI-G01-S2-C06-001 | en p2 | concept | P | 122.7 | 175.1 / 204.5 |
  | PRI-G02-S1-C02-005 | en p3 | visual | H2 | 41.4 | 42 / 63.4 |

- **规律**：同一页中文通常不溢出、英文溢出（`blockH` 明显小于 `childH` 也说明盒高被压），即 G-045 的「en = zh ×2.5，最坏 ×4.1」才是真正的自变量。
- **处置**：判定溢出风险只看「该页加权字数 / 该阶段预算」和「英文相对中文的膨胀倍数」，不要按版式名单规避。

### G-065 一个主题到底卡在哪道门禁：三分钟自查流程

1. 读 `scripts/state/bundle-v2/work/<KEY>/<fingerprint>/` 下：
   - `checkpoint.json` → `round`（=9 即预算耗尽）
   - `math-review.json` → `verdict` / `issues[]`
   - `ready/<variant>/png/manifest.json` → `status`、`pages[].errors`、`maxGap`
2. 读 `data/research/2026-12-04/blocked-13/evidence.json`（14 条快照）里的 `final_gate` 与 `final_feedback`，直接知道卡的是 `communication` 还是 `audit`。
3. 需要逐元素定位时用 `data/research/2026-12-04/blocked-13/harness/{render_nocomm.py,overflow.py,verify.py}` 复现（含 `raw/sweep2.json` 的全量 manifest 快照）。
4. 结论落表：`主题 / 页 / layout / 元素 / 门禁 / 实测值 vs 预算 / 改法`。没有这三步请不要写"修好了"。

---

## 90 · 待验证 / 需拍板

### 需要 owner 授权才能动的机制层（G-033，改了才能根治）

1. **render/浏览器审计前置**，或每轮 feedback 携带全部确定性门禁错误 —— 现在 11/14 主题的版式缺陷从未被看见（G-016/G-017）。
2. **`.block` 容器自适应**，或在渲染前直接拒绝「图 + 2 块」页面 —— 26 条 `blockH=42` 与 6 个主题死局（G-018）。
3. **`numeric_tokens` 改多重集比较**（去顺序敏感、`5-minute` 不当减号）—— 解 G-021 / G-022，C02-005 现在数学上无解。
4. **英文页预算 135 → 160**（`+25` → `+50`）—— 一次过 C02-002 / C06-001 / S2-C03-001 三个纯通信主题（G-020）。
5. **数学评审回填「上一轮 issue 是否已解决」+ 同草稿稳定性校验** —— 7 个主题 18 次 pass↔fail 翻转（G-023）。

#### 需要用户拍板的内容口径（8 个主题，见 `blocked-13/README.md` §8）

- C06-001：是否引入「正方形是特殊长方形」；6 卡还是 7 卡。
- C06-003：一年级是否允许「等腰直角三角形」（加定义会超封面 80 预算）。
- C02-001：英文「组数在前 / 加数在前」的口径。
- C02-005：`numeric_tokens` 顺序敏感已构成门禁矛盾（G-021）。
- 其余 4 个：教材版本/超纲边界存疑，需按沪教版核对。

#### 数据缺口（不是阻塞项）

- 正样本容量上限**未探顶**：summary/comparison/cover 仍有 2.5–5.8 行 slack，G-041 的数字是下界。
- `倍` / `向不同方向` 在 17 个正样本里 0 次出现，其英文写法仅来自失败面评审（标 `[推断]`）。
- 102/102 变体 `review.visual=pending`：`VISUAL_SKIPPED` 不含视觉结论（G-062）。
- 30 个 seal 拦截主题尚未逐个 inspect，无法与 14 个 blocked 做同口径比较（G-005）。
- 英文预算提到 160 后是否引起新的版式溢出（字数↑但容器不增），需实测。

---

## 95 · 阻塞面专项：BLOCKED 分类与处置（2026-12-05 实测，n=118）

### G-066 BLOCKED 不是单一原因：先按 error 前缀分组再动手

- **实测分布**（`jobs.sqlite3`，status='BLOCKED'，共 118）：
  - `repair budget exhausted` — **71**（60%）
  - `existing unpromoted assets without matched seal` — **36**（31%，另见 G-005 / G-068）
  - `malformed model review output after bounded retries` — **8**
  - `Pi authentication/permission failure (401/403)` — **2**（另见 G-070 的全局 fatal）
  - `bilingual math reviewer blocked` — **1**
- **判定规则**：`select substr(error,1,45) t,count(*) n from jobs where status='BLOCKED' group by t order by n desc`。
- **处置**：不同前缀的处置完全不同，禁止一律 `retry`；先分组再对症。

### G-067 「repair budget exhausted」是预算耗尽，不能靠无限 retry 空转

- **症状**：71/118 阻塞于此；`work/<KEY>/<fp>/checkpoint.json` 的 `round` 已到上限（9）。
- **处置**：`inspect --topic <K>` 看 `checkpoint.round` 与 `math-review.json`；确需续跑用 `retry --key <K> --repair`（可带 `--candidate <修正后的完整双语 JSON>`）**显式续预算**；先按 G-016 / G-017 / G-065 读 `final_gate` 定位卡在哪道门禁，别把"再试一次"当修复。

### G-068 批量确认「existing unpromoted assets」→ 走 adopt-existing 补 seal，绝不删资产

- **症状**：36 个一入队即 BLOCKED，error 列出既有 6 个 slot（xhs/douyin/wechat × zh/en）。
- **前置**：需 owner 明确"既有资产已确认通过"。adoption 会跑一次独立数学复核 + 渲染校验并补 `seal`，状态转 `MANUAL_REVIEW`（**仍非人工认证**）。
- **执行约束**：`adopt-existing` 需要 controller 锁，并与 runner 的 Git journal 冲突，**必须先安全停控制器**；逐条 `adopt-existing --topic <K>`，不能并发。
- **禁止**：删除/覆盖既有笔记资产；没有可信 seal 时不能用当前文件"造 seal"（`recover-seal` 仅在原 seal 仍匹配时可用）。

### G-069 「malformed model review output」是模型输出格式问题，不是数学错

- **症状**：8 个；error 前缀 `malformed model review output after bounded retries`。
- **处置**：排查 provider/模型输出的 JSON 稳定性、输出约束与模型版本；**不要**据此改题目内容。凭据与模型稳定后对这些 key `retry` 即可。

### G-070 Pi 401/403 会让控制器 fatal 全局停摆（不是单条 BLOCKED）

- **实测**：2026-12-04 19:49Z（本地 12-05 03:49）控制器 `fatal = "Pi authentication/permission failure (401/403); check provider credential configuration"`，整轮停止（`drained=false, all_completed=false`），当时 `PENDING 634 / VISUAL_SKIPPED 386 / BLOCKED 118`；另有 2 条 job 级 401/403。
- **处置**：先修 `~/.pi/agent/models.json` 的 provider 配置与 `IAUTO_API_KEY`/权限，确认鉴权有效后再用 `run --all --sync --concurrency 4` 重启；否则一启动就再次全挂。重启与 caffeinate 见 `docs/pi-agent-restart-2026-12-04.md`。

### G-071 统计口径：`VISUAL_SKIPPED` 是完成，别和 BLOCKED 混算

- **实测**：截至 2026-12-05 04:12Z：`VISUAL_SKIPPED 386`（完成）、`BLOCKED 118`、`PENDING 634`，合计 1138。
- **处置**：完成率用 `VISUAL_SKIPPED`（及 `MANUAL_REVIEW/VERIFIED`，如存在）；阻塞率用 `BLOCKED`；`PENDING` 是未动。`VISUAL_SKIPPED` 仅表示数学审校 pass、视觉按策略跳过（G-062），不是视觉验收。

## 96 · 阅读稿、源稿与导出一致性（2026-12-21）

复现命令为 `python tools/note_audit.py --topic "$ID" --out /tmp/one.jsonl`。基线、前后页码和警告范围见 [审计记录](note-audit-2026-12-21/README.md)。

### G-072 图库能打开，静态构建却拒绝 PNG

- **现象**　3,720 张 fig 图片混入清单目录，建站报 stale or unexpected PNG。只复制卡片会导致正文缺图。
- **方法**　迁移到同版本 figures，校验引用、可解码性与文件集合。原版 ZIP 只含有序 card 文件。同步版另用 illustrations.json 记录图名、说明和摘要，按哈希原样打包。禁止放松 read_cards。

### G-073 改良稿被旧 JSON 重建覆盖

- **现象**　3,702 份阅读稿无法由当前 content.json 原样重建。直接跑 build 会消掉后加的解释。
- **方法**　逐页对照三平台和双语内容。把有价值的推理带回结构化字段，在独立目录构建，实际导出后比对 PNG 与 ZIP。过渡期明确标出原版下载。

### G-074 容器在框内，图注或区块文字越界

- **现象**　SUP-CRS-011 封面图注压住结论。flex 和 grid 可以把外框压小，内部仍溢出。
- **方法**　量 img、svg、figcaption、block 与父框；减少重复提示、调整空隙、拆页。再查 SVG 字号及碰撞。缩小图形会让标签难读。

### G-075 竖线被吞掉，条件发生变化

- **现象**　SUP-JUN-011、012 第 2 页出现空段、单独的 a 和句号。绝对值被拆掉，负数反例直接推翻正文。
- **方法**　检测空 lead 和独立标点。对照 MathML 与原题，用 a=−5 验证 √(a²)=5。竖线也用于条件概率和行列式，不允许正则全局补线。

### G-076 标题像答案，却重复了题目

- **现象**　PRI-G06-S1-C01-003 答案页标题写 30 和 45，结果是 15 与 90。
- **方法**　独立分解素因数，再验 15×90=30×45。核对标题、正文和中英文反馈；匹配数字集合不足以验证数学。

### G-077 译文变长或改变了条件

- **现象**　复测仍有 158 个英文版本触发边界检查。分数系数、分式方程、百分点和相对增幅也常被混用。
- **方法**　保留定义域、量词、符号与单位，先删重复结论。20% 变到 25% 增加 5 个百分点，相对原值增幅为 25%。用反例检查两种语言的断言。

### G-078 语法通过不代表教学通过

- **现象**　卡片有 practice 和 answer，仍可能题目缺条件、图示提前给答案、计算与题目不一致。
- **方法**　单独会话重算原题和候选稿，核对同一模型的参数和反馈。模型复核属于机器证据。图形、视觉与真实受众检查分开记录，未运行写 NOT_RUN。

### G-079 两个编辑抢同一目录或推送失败后重复提交

- **现象**　同一 ID 六版分开抢占会造成翻译和图示漂移。commit 成功不保证远端已更新。
- **方法**　按 ID 固定分片，两份临时目录，单控制器锁。先写 pending 日志，逐 ID 提交和非强制推送，核对远端 SHA 再记 pushed。工作树脏时停机核对，不自动 reset。不要在进程日志输出认证信息。

### G-080 macOS 的临时路径触发视频测试防护

- **现象**　13 项视频回归在 /var 符号链接边界报错。
- **方法**　使用 `TMPDIR=/private/tmp python -m unittest discover -s tests -v`。无需删除路径检查或跳过回归。

### G-081 Skill 六版通过，正文数字仍可能不同

- **现象**　首轮 ALE-P1-C05-04 英文封面漏列三个特殊角，Q3 又比中文“第三象限”多一个数字。ALE-P1-C08-05 英文把积分下限 1 在正文多写了一次。两篇公式结构均通过 Skill 校验。
- **方法**　加跑 scripts.bundle.structural，先对齐对应字段的数字和运算符，跨语不合格字段成对保留旧文。整页溢出时双语一起退回该页，重新独立审查最终版本。提交前再查单位和解数等语义冲突。该规则会提示等义写法，不能由机器擅自删除数学条件。
