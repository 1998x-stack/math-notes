# 已通过门禁的 17 个主题：可复用写作规范（实测报告）

生成时间：2026-12-04
样本批次：pi 生产流水线（PID 47903）中状态为 `VISUAL_SKIPPED` 的 17 个小学主题
证据根目录：`notes/**`（成品）、`scripts/state/bundle-v2/work/**`（草稿与评审轨迹）

> 本报告只描述**自动化门禁已通过**这一事实。这 17 个版次的视觉评审在流水线中被显式跳过
> （`visual-reviews.json` → `"NOT_RUN: visual review explicitly skipped for production"`，
> 102/102 版次均为 `pending`）。所以：**能证明「不溢出、不违规、双语结构对齐」；
> 不能证明「好看」。** 文中不出现任何视觉质量结论。

---

## 1. 样本与方法

### 1.1 样本量

| 维度 | 数量 | 来源 |
|---|---|---|
| 主题 | 17 | 任务指定清单 |
| 版次（edition） | 102 = 17 × 6（zh-CN/en × xiaohongshu/douyin/wechat） | `notes/<stage>/<track>/<unit>/<ID>/<lang>/<platform>/` |
| 卡片 | 624 | `content.json` 逐卡计数 |
| PNG | 624 | `png/manifest.json` 的 `files[]`，102/102 `status=PASS` |
| `review.md` 数学评审 | 102 份，全部 `verdict=pass` | `review.md` 内嵌 JSON |
| 修复轨迹 `checkpoint.json` | 17 份（`round` 0–5） | `work/<KEY>/<fingerprint>/checkpoint.json` |
| 失败面对照 | 14 个 `BLOCKED` 主题的 gate 反馈 | `scripts/state/bundle-v2/progress.json` + 各自 `checkpoint.json` |

固定项（100% 一致，非策略选择而是流水线路由结果）：`theme=matcha`、`mode=student-feed`、
`content_type=notes`、`stage=primary`、`skill_version=4.0.0`。

### 1.2 复现方式（全部只读）

```bash
python3 data/research/2026-12-04/passed-17/collect_metrics.py   # 内容+manifest 统计 -> metrics.json
python3 data/research/2026-12-04/passed-17/measure_capacity.py  # 104 份 note.html 的渲染实测 -> capacity.json
python3 data/research/2026-12-04/passed-17/collect_metrics.py   # 再跑一次把渲染结果并入 metrics.json
```

`measure_capacity.py` 用 Playwright 无头 Chromium（1080×1440）以 `file://` 只读加载每份
`note.html`，量出每个文本元素的实际行数与每张卡片的**富余高度**。它对仓库零写入。

### 1.3 「实测」与「推算」的分界（全文遵守）

- **实测**：直接来自文件字段（`content.json` / `manifest.json` / `review.md` / `checkpoint.json`）
  或在无头浏览器中量出的像素与行数。
- **推算**：由实测值加上 CSS 常量（字号 76/48px、正文宽度 936px、卡片可用高 1095–1140px）算出的
  外推结论，标注为「推算」。

关键背景事实（实测，来自 `.pi/skills/math-note-design/assets/card.css` + manifest 常数）：
**student-feed 模式下字号是写死的，不做自动缩放**（内页 h1 76px、正文 48px、卡片标题 116px），
因此 `manifest.headlinePx180` 在样本内只有 12.7（内页）/19.3（zh 封面）/18.7（en 封面）三个取值，
**它衡量的是布局常量，不是文本适配压力**。`phoneBodyMin` 在本批次恒为 16.0（n=624），同样无信息量。
真正会随内容变化的门禁量只有 `headlineLines`（标题换行数）、`maxGap`（两处例外，见 §3.3）和
`errors`（溢出/越框，本批次 0 条）。

---

## 2. 结构基线

### 2.1 卡片数与版式序列（实测，n=102）

- 每版次卡片数：min 4 / 中位 6 / max 10 / 均值 6.1（n=102）
- 14 种版式序列里最高频的是 `cover > concept > derivation > concept > derivation > summary`（18/102）；
  其次是 `cover > concept × 4 > summary`（12/102）
- **8 种版式中 `map` 从未使用（0/624）**；实际用到的 7 种及其占比：
  `concept` 324（51.9%）、`cover` 102（16.3%）、`summary` 96（15.4%）、`derivation` 54（8.7%）、
  `visual` 30（4.8%）、`methods` 12（1.9%）、`comparison` 6（1.0%）
- zh-CN 与 en 的版式序列 **17/17 完全相同**，卡片数 17/17 相同（`bundle.py` 结构对齐门禁的强制结果）

### 2.2 purpose（教学功能）序列（实测，n=102）

| purpose | 每版次出现次数 | 说明 |
|---|---|---|
| `hook` | 恰好 1（第 1 页） | 17/17 主题；`communication.py` 强制 |
| `example` | 恰好 1 | 17/17 |
| `practice` | 恰好 1 | 17/17 |
| `answer` | 恰好 1 | 17/17，且**紧跟在 practice 的下一页（i+1）**，102/102 |
| `explain` | 0–3（16/17 主题 ≥1 页） | 150 页 |
| `recap` | 0–3 | 66 页（9 主题设 recap，8 主题不设） |
| `diagnosis`/`action` | 0 | 属 parent-feed，本批次不用 |

最高频完整序列：`hook > explain > example > practice > answer > recap`（30/102）。
「一例一练一答」是硬骨架，`explain` 与 `recap` 是唯一的弹性位置。
多出的 recap 页来自预算超限后的拆页：`PRI-G02-S1-C03-001` 有 3 页 `summary`（1–3 行/4–6 行/7–9 行
乘法表），起因是第 8、9 页加权字数 115.0 / 112.6 超过 110 的预算（见 §7.2）。

### 2.3 layout × purpose 的搭配（实测）

- `concept` 承担 `explain`（162）/`example`（54）/`practice`（102）/`answer`（48）
- `summary` 承担 `recap`（72）/`answer`（24）
- `derivation` 承担 `example`（27）/`answer`（18）/`explain`（9）
- `visual` 只出现在 `explain`（24）与 `example`（6）
- `comparison` 只出现 1 次/主题，用 `role: wrong` + `role: correct` 成对标注（12 个 block 实例）
- **`practice` 页 102/102 都用 `concept` 版式**；`answer` 页用 `concept`/`summary`/`derivation` 三种
  版式轮换。即：功能要可预测，版式要有变化。

### 2.4 每卡 blocks 数（实测，n=624）

| layout | 0 | 1 | 2 | 样本 |
|---|---|---|---|---|
| cover | 42 | 60 | 0 | 102 |
| concept | 54 | 162 | 108 | 324 |
| derivation | 0 | 0 | 54（恒为 2） | 54 |
| summary | 0 | 48 | 48 | 96 |
| methods | 0 | 6 | 6 | 12 |
| comparison | 0 | 0 | 6（恒为 2） | 6 |
| visual | 18 | 12 | 0 | 30 |

上界 2 = `profiles.json` 里 `primary.max_blocks=2`。**没有一页用过 3 个 block。**
`derivation` 恒为 2 步、`comparison` 恒为 1 组对照，是版式语义决定的。

### 2.5 字段出现率（实测，n=624）

- `cue` + `takeaway`：**624/624 每页都有**（`communication.py` 强制；`cue` 是 `takeaway` 的标签）
- `lead`：cover 102/102、methods 12/12、summary 72/96（75%）、derivation 48/54（89%）、
  concept 228/324（70%）、visual 18/30、comparison 0/6
- `formula`（MathML）：300/624，分布在 explain 90 / example 72 / answer 72 / practice 60 / recap 6
- 几何/语言类主题（如 `PRI-G02-S1-C05-002` 观察物体）**整册 0 个 formula**，用 `lead` 承载命题

### 2.6 block.title 用词（实测，n=456 个 block 实例）

zh 侧中位数 3 字（p25=2，p75=4，max=5），实际词表是**动作或关系短语**：
`检查 / 为什么 / 比较 / 题目 / 关键 / 验算 / 依据 / 推理 / 分组 / 顺序 / 变化 / 提示 / 线索 / 记住`。
`comparison` 用「先加：错 / 先除：对」把正误写进标题（配合 `role`），不靠颜色区分。

---

## 3. 容量基线（最关键）

### 3.1 判定方法

门禁真正卡的是 `audit.py` 的 `errors`（越框、裁切、标题行数超限、正文 <15px@360px），
本批次 624 页 **0 条 error**。为了知道「离上限还有多远」，逐页量了**富余高度**：

```
avail     = content 盒内高（实测 1082–1140px；封面最小 1082）
intrinsic = Σ 子元素固有高度 + 声明的 24–32px 间距
              （.blocks 是 flex:1 会被拉伸，改用其内部 block 高度和；两列网格取较高列）
slack     = avail − intrinsic
```

`slack` 单位同时给出像素与「正文行数」（除以该页正文行高 68.16px）。

**这是本报告最有力的证据**：`slack` 全样本 min = **6px**，英文 concept 卡最小只剩 **0.26 行**，
methods 卡只剩 **0.09 行**。也就是说这批样本**已经把版面撑到了上限附近**，
因此「实测最大值」不是一个宽松的、远未触顶的数字，而是对真实上限的紧密估计。

### 3.2 实测安全上限表（按 layout，zh-CN 与 en 分开）

字符数 = 去掉空白后的字符数，直接可数。max 列是**该 layout 在 102 个通过版次中的最大实测值**；
括号内是样本数。en 是绑定约束（同义内容 en 字符数约为 zh 的 2.5 倍，见 §5.3）。

| layout | 语言 | h1 标题 | block.title (H2) | 单 block 正文 (P) | 每页 block 正文合计 | lead | takeaway | 正文行数/页 |
|---|---|---|---|---|---|---|---|---|
| cover | zh-CN | 9（n=51，全 1 行） | 4（n=30） | 18（n=30） | 18 | 25（n=51） | 16（n=51） | 5.2 |
| cover | en | 20（n=51，2 行；1 行上限 15） | 10（n=30） | 49（n=30） | 49 | 51（n=51） | 78（n=51） | 5.2 |
| concept | zh-CN | 14（n=162；1 行上限 13，n=159） | 5（n=189） | 62（n=189，3 行） | 62（n=135） | 31（n=114） | 23（n=162） | 7.2 |
| concept | en | 26（n=162；1 行上限 21，n=129） | 20（n=189） | 108（n=189，3 行） | 128（n=135） | 83（n=114） | 58（n=162） | **8.2** |
| derivation | zh-CN | 14（n=27，全 1 行） | 5（n=54） | 23（n=54） | 36（n=27） | 22（n=24） | 21（n=27） | 6.2 |
| derivation | en | 22（n=27；1 行上限 18） | 15（n=54） | 56（n=54） | 85（n=27） | 51（n=24） | 43（n=27） | **9.2** |
| summary | zh-CN | 8（n=48，全 1 行） | 5（n=72） | 84（n=72，3 行） | 84（n=48） | 20（n=36） | 24（n=48） | 7.2 |
| summary | en | 22（n=48；1 行上限 18） | 21（n=72） | 130（n=72，4 行） | 130（n=48） | 42（n=36） | 46（n=48） | 8.2 |
| visual | zh-CN | 8（n=15，全 1 行） | 2（n=6） | 15（n=6） | 15 | 25（n=9） | 22（n=15） | 5.2 |
| visual | en | 24（n=15；1 行上限 21） | 3（n=6） | 45（n=6） | 45 | 75（n=9） | 56（n=15） | 6.2 |
| methods | zh-CN | 11（n=6，全 1 行） | 4（n=9） | 17（n=9） | 32（n=6） | 20（n=6） | 16（n=6） | 5.2 |
| methods | en | 24（n=6；1 行上限 20） | 16（n=9） | 37（n=9） | 74（n=6） | 41（n=6） | 38（n=6） | 6.2 |
| comparison | zh-CN | 7（n=3，全 1 行） | 4（n=6） | 0（只有 math） | 0 | —（无 lead） | 14（n=3） | 2.2 |
| comparison | en | 19（n=3，全 1 行） | 19（n=6） | 0 | 0 | — | 30（n=3） | 2.2 |

配套的富余量（实测，`slack` 的最小值 / 单位「正文行」）：

| layout | slack 像素 min | slack 正文行 min（zh / en） | 卡片数 |
|---|---|---|---|
| concept | 18 | 0.99 / **0.26** | 324 |
| derivation | 18 | 2.13 / **0.26** | 54 |
| methods | 6 | 2.10 / **0.09** | 12 |
| visual | 27 | 1.47 / **0.40** | 30 |
| summary | 173 | 3.23 / 2.54 | 96 |
| comparison | 374 | 5.37 / 5.84 | 6 |
| cover | 203 | 4.85 / 2.79 | 102 |

**读取方式**：concept 的 en 上限 ≈ 8.2 + 0.26 ≈ **8.4 行**（推算）；把规则定成 **8 行**留一点余量。
summary / comparison / cover 的 slack 还有 2.5–5.8 行，**说明这三类的上限没被样本探到**，
它们的「实测最大值」只是下界，不是上限（见 §8）。

### 3.3 关于 H2（block.title）的诚实结论

**实测：456 个 block 实例的 H2 全部渲染为 1 行**（无一例外，n=456）。实测最大 5 汉字 / 21 字符。
但样本从未把 H2 撑到换行，所以 **5 汉字不是上限，只是观测到的最大值**。
按 CSS 推算（全宽 936px、H2 48px）单行约可容 19 汉字 / 39 拉丁字符——**这条是推算**。
可判定的写法是「H2 必须是 2–4 字的标签，不做句子」，实测中位数 3 字，与推算上限相距很远。

### 3.4 每行能放多少字（半实测半推算）

用实测的 (字符数 → 行数) 反解，得到单行容量（含数字、标点更窄的影响）：

- 正文 48px：约 **19–21 汉字/行**，约 **34–36 拉丁字符/行**
  （实测：concept zh 62 字 = 3 行 → 20.7 字/行；concept en 108 字符 = 3 行 → 36 字符/行）
- 内页 h1 76px：约 **12–13 汉字/行**（推算 936/76 = 12.3；concept 实测 13 字 = 1 行、14 字 = 2 行 ✔；
  derivation 的 14 字符标题仍为 1 行是因为其中含较窄的数字），en 约 **21 字符/行**（实测 1 行上限 21、2 行最小 18 ✔）
- 封面 h1 116px：约 **8 汉字/行**（实测 1 行上限 9，含窄字符；推算 936/116 = 8.07）

数字与标点窄于汉字，所以「9 个字符的封面标题」仍可能是 1 行。**不要用字符串长度公式判断，
要用「汉字数」判断**。

### 3.5 manifest 里哪些量不能用

| 字段 | 结论（实测） |
|---|---|
| `headlinePx180` | 布局常量：内页恒 12.7、封面 zh 19.3 / en 18.7。**不反映文本压力** |
| `phoneBodyMin` | 陡 624/624 = 16.0。**无信息量** |
| `maxGap` | concept/derivation/summary/methods/comparison 恒为 **26**（n=492，元素被 flex 拉伸填满），**完全无信息量**；只有 cover（229–661，n=102，来自 `margin-top:auto`）与 visual（26–131，n=30）有信号 |
| `headlineLines` | **唯一会随文本变化的量**。越限即 error（内页 >2、封面 >2.12） |
| `warnings` | 见下 |

`warnings` 实测分布（n=624 页）：
- `cover :: large inter-section gap; inspect optical balance` 102/102 —— **封面的结构性噪声，不是缺陷**
- `visual :: SVG label below 8px at phone preview` 12×(A,B,C,A′,B′,C′) + 6×(x,y)→(x−4,y+1) + 6×(x,y)→(−y,x)
  —— 12 张 `geometry-transform` 预设（`PRI-G02-S2-C06-002`）的固有标签偏小；属预设限制，非作者文本问题

---

## 4. 图形基线

### 4.1 用不用图（实测）

| 项 | 数值 |
|---|---|
| 带图卡片 | 54 / 624 = **8.7%** |
| 完全不用图的主题 | **13 / 17** |
| 用图主题 | 4 个：`PRI-G01-S2-C06-002`（`figure_scene`，4 页/版次）、`PRI-G02-S1-C02-003`（`figure_spec: area-grid`，2 页）、`PRI-G02-S1-C05-002`（`figure: cylinder` 预设，1 页）、`PRI-G02-S2-C06-002`（`figure_spec: geometry-transform`，2 页） |
| **练习页带图** | **0 / 102** ← 硬规则，见 §7 |

也就是说：**图不是必需项。**小学算术/数感类主题（口诀、进位、退位、运算顺序、数的读写、
时间、质量）全部纯文本 + MathML 完成；图只出现在「形状/空间」这类必须看的主题上。

### 4.2 图元种类（实测，`figure_scene` 全量 24 页）

只用了 DSL 25 种可用的 **3 种**：`point` 120 个、`polygon` 30 个、`circle` 6 个。
没有用 function/tangent/constraint/angle/right-angle/equal-mark 任何一个。
→ 小学几何的图元需求极窄，**能把「点 + 多边形 + 圆」做对就够了**。

`figure_spec` 只用了 2 个预设：`area-grid`（rows/columns 12 页）、`geometry-transform`（operation 12 页）；
`figure` 旧预设只用了 `cylinder`（6 页）。

### 4.3 bounds 选择（实测，4 个取值就覆盖全部 24 页）

| bounds | 宽高比 | 用途 |
|---|---|---|
| `[0,8,0,3.5]` | 2.29 | 双图形并排（长方形+正方形） |
| `[0,8,0,3.6]` | 2.22 | 双图形并排（三角形+圆） |
| `[0,5,0,3]` | 1.67 | 单图形（例题长方形） |
| `[0,4,0,3.6]` | 1.11 | 单图形（答案正方形，偏方） |

规律（实测）：`xmin = ymin = 0` 恒成立；**高 3–3.6、宽 4–8**，即一律「扁」的视窗。
所有点都在 bounds 内（24/24 校验通过）。图形在页面上的实际占高：`concept` 固定 **430px**
（= 可用高的 38%）、`visual` 438–508px。

### 4.4 label 策略（实测 + 一条硬规则）

- **24/24 `figure_scene` 卡的所有 point 都是 `label:false`**——因为正文从不引用字母。
  实测文字只写「4条边/4个角/对边相等」这类**属性**，不写「A、B、C」。
- 反例（失败面，`PRI-G01-S2-C06-003` p5，P1）：
  > "The English answer block says 'B, C: ... A, D ...' but every point in the page-5 figure_scene
  > has label:false, so B/C/A/D are not visible."
  → **正文引用字母 ⇔ 该点必须 `label:true`；不引用 ⇔ 必须 `label:false`。** 二者必须同时满足。
- 另一条反例（`PRI-G02-S1-C04-001` p4，P1）：文字说「中间的 O 是顶点」，但图只画了 A、O、B 点标签，
  没有画出 `∠AOB` 这个角名 → 引入未解释记号。小学阶段**不引入未在图上出现的记号**。

### 4.5 「图与答案严格对应」的正面范例

**范例 1 — `PRI-G01-S2-C06-002` p2「长方形和正方形」（`figure_scene`，全 `label:false`）**
复算（本次独立计算，与 `math_review.json` 一致）：

```
长方形 A(0.5,0.7) B(3.5,0.7) C(3.5,2.3) D(0.5,2.3) → 边长 [3.0, 1.6, 3.0, 1.6]   对边相等 ✔
正方形 E(4.8,0.7) F(6.4,0.7) G(6.4,2.3) H(4.8,2.3) → 边长 [1.6, 1.6, 1.6, 1.6]   四边相等 ✔
```

正文写「长方形：4条边，对边相等…正方形：4条边都相等」——**图上「长宽不等 vs 四边相等」可直接看出来**，
文字断言的每一条都在图上有对应的视觉证据；反之图上没有任何文字没提到的信息。

**范例 2 — `PRI-G01-S2-C06-002` p3「三角形和圆」**

```
三角形 I(1,0.8) J(3.8,0.8) K(2.4,2.8) → 边长 [2.8, 2.441, 2.441]（3 条边）
圆 O(6.2,1.8) r=1 → x∈[5.2,7.2] y∈[0.8,2.8]
```

正文「三角形：3条边，3个角。圆：由曲线围成，没有角」——三角形有顶点、圆无顶点，图上直观可判。
两图形 x 向不重叠（1–3.8 vs 5.2–7.2），无歧义。

**范例 3 — `PRI-G02-S1-C02-003` p3/p4（`area-grid`，同一块 12 格读两次）**

```
p3: rows=3, columns=4  caption「3 行，每行 4 个」 formula 12÷3=4  takeaway「每份 4 个」
p4: rows=4, columns=3  caption「每列 4 个，共 3 组」 formula 12÷4=3  takeaway「分成 3 组」
```

同一个 12 格阵列旋转 90° 表达「按份分」与「按组分」两种除法含义，`rows×columns` 与除数/商的
取值一一对应（12÷3=4 ↔ 3 行每行 4 个）。这是本批最好的「参数即数学」范例：**改参数就必须改算式**。

**范例 4 — `PRI-G02-S2-C06-002` p2/p3（`geometry-transform`）**
p2 `operation: translation` 配「方向、大小、形状都不变」；p3 `operation: rotation` 配
「固定中心或轴不动，图形绕它转」。图元语义与文字定义一一绑定，且 p6 答案页复述保留「中心或轴」
两个条件（该页正是从 P1 缺陷修复而来的，见 §7.4）。

---

## 5. zh / en 双语规范

### 5.1 硬门禁：数字与算符逐字段对齐（实测，`scripts/bundle.py::structural`）

`bundle.py` 对每个 `TEXT_FIELDS` 与 MathML 的 mtext 抽取 **numeric_tokens**
（`\d+(\.\d+)?`、`≤ ≥ ≠ = < > ± % × ÷`、邻接数字的 `+/-`），并要求 zh 与 en **在同一字段、同一卡片下标上
token 元组完全相等**。mtext 内部的散文可以翻译，但**数字不许变**。

本批 17 个主题中有 **4 个**因此修理过（`checkpoint.json` 的 `feedback`；表中第 5 行是失败面样本）：

| 主题 | 报错 |
|---|---|
| `PRI-G01-S2-C06-002` | `/cards/2/takeaway` expected `[]` actual `["3","3"]` —— zh 是「三角形有边也有角；圆没有角。」（无数字），en 自作主张写成 "Triangle: **3** sides and **3** angles"。修复＝把 en 的数字删掉。**en 不得增补 zh 没有的数字** |
| `PRI-G01-S2-C07-001` | `/cards/2/blocks/0/text` expected `["1"]` actual `["=","1"]` —— en 写了 "= 1" |
| `PRI-G02-S1-C06-001` | `/cards/1/lead` expected `["123","3"]` actual `["1","2","3","3"]` —— zh 用了带圈数字「**①②③**」，`unicodedata.normalize("NFKC")` 把它们折成连写的 `123` 成一个 token；en 的「①, ② and ③」折成 `1`,`2`,`3` 三个 token。**带圈数字不要连用** |
| `PRI-G02-S2-C01-001` | `takeaway`/`title` expected `[]` actual `["×","÷"]` —— zh 用文字「乘除/加减」，en 写成 "× and ÷"。修复＝en 展开为 "multiplication and division"。**en 不得用符号替换 zh 的文字** |
| `PRI-G02-S2-C07-001`（失败面） | expected `["3","6","0","2","4","6"]` actual `["6","3",...]` —— 顺序不一致也算失败 |

→ **写英文时必须「把中文里的每个数字和算符原样搬到同一字段」**，包括列表分隔符的处理方式。

### 5.2 术语表（只收录本批实测出现的对照）

| 中文 | 样本中的英文 | 出处（实测） |
|---|---|---|
| 角 / 直角 / 没有角 | angle(s) / right angle / no angles | `PRI-G01-S2-C06-002`（15 处） |
| 从不同方向看物体 | **Views** of one object | `PRI-G02-S1-C05-002` title |
| 每个方向看到的形状 | the shape seen from **each direction** | 同上 lead |
| 方向不同，形状可能不同 | Different **views** can show different shapes | 同上 takeaway（保留「可能/may」） |
| 约（重） | about | `PRI-G02-S2-C05-001`（10 处，一律 about，未用 approximately） |
| 口诀 / 七八五十六 | fact / seven eights are fifty-six | `PRI-G02-S1-C03-001` |
| 7 的乘法口诀 | The 7 times table | 同上 |
| 被除数/除数/商 | dividend / divisor / quotient | `PRI-G02-S1-C02-003` |
| 余数 / 13÷4=3……1 | remainder / 13 ÷ 4 = 3 **R** 1 | `PRI-G02-S1-C03-002`（mtext 由「……」改为 "R"） |
| 进位 / 连续进位 | carrying / successive carrying | `PRI-G02-S2-C04-001` |
| 退位 / 连续退位 | borrowing / successive borrowing | `PRI-G02-S2-C04-002` |
| 数位 / 个位十位百位千位 | place value / ones, tens, hundreds, thousands | `PRI-G02-S2-C02-001` |
| 千克 / 克 | kilogram (kg) / grams (g) | `PRI-G02-S2-C05-001/003` |
| 进率 | （1千克=1000克 → 标题用) Converting grams and kilograms | `PRI-G02-S2-C05-003` |
| 平移 / 旋转 / 中心 / 轴 | translation / rotation / centre / axis | `PRI-G02-S2-C06-002` |
| 正方体 / 正方形 / 长方形 / 圆 | cube / square / rectangle / circle | `PRI-G02-S1-C05-002` |
| 搭配 / 上衣 / 裤子 | outfits / tops / pairs of trousers | `PRI-G02-S1-C06-001` |
| 秒 / 分 | seconds / minutes | `PRI-G02-S2-C03-003` |
| 平均分 / 按组分 | sharing / grouping | `PRI-G02-S1-C02-003` |

**未在样本中出现（不可引用为实测）**：`倍`、`向不同方向`、`approximately`。
`倍` 的正确目标写法来自失败面的评审意见（§7.3），**不是这 17 个正样本里的用法**。

### 5.3 长度膨胀系数（实测）

en 与 zh 的 block 正文总字符数之比：min 1.00、中位 **2.50**、max **4.11**（逐主题，n=17）。
逐字段看：concept takeaway zh 中位 11 → en 中位 29（2.6×）；concept lead 13 → 30.5（2.3×）；
concept block 正文 13 → 34（2.6×）。

→ **中文写完按 ×2.5 预留，最坏 ×4.1 的账号（`PRI-G02-S2-C01-001`：9 → 37 字符）**
是因为中文只有「先减/再加」两个字的 block 标题式短句。

### 5.4 双语等价写作 checklist（从 17 个正样本归纳，每条都可判定）

1. [ ] 卡片数、版式序列、purpose 序列 zh/en **完全相同**（17/17 实测；`check_variants.py` 强制）
2. [ ] 每个字段的 numeric token 元组 **逐一相等**（§5.1；这 17 个主题中 4 个因此返工）
3. [ ] MathML 的 `<mn>`/`<mo>` 完全相同，**只允许 `<mtext>` 的散文被翻译**
4. [ ] 条件词一个不能丢：`可能/may`（不是 always）、`约/about`、`同样大小/same-size`、
   `中心或轴/centre or axis`、`向不同方向/in different directions`（§7.4 全部为真实返工点）
5. [ ] en 侧 **不得出现汉字**（`audit.py` 硬检查 `untranslated visible Chinese content`）
6. [ ] 中文里的中式数学符号必须本地化：`……` → `R`、`□` 保留为 `□`（实测）
7. [ ] 英文 `series` 用 `Primary …, Grade Two · <unit>` 句式；`title` 是主题的名词短语
   （`图形的特征 → Properties of shapes`），封面 `h1` 可以是更短的版本（`Shape properties`）
8. [ ] `cue` 译成 1–3 词祈使短语；**同一语义在多册之间不统一是实测存在的现象**
   （practice 的 cue 出现了 Try it / Try it yourself / Try alone / Work alone / Decide alone），
   单册内部一致即可，不要跨册推断统一译法
9. [ ] 英文标题遵守 2 行预算：内页 1 行 ≤21 字符、2 行 ≤26 字符（实测，§3.2）

---

## 6. 练习与答案

### 6.1 配对方式（实测，n=102 版次）

- 每版次 **恰好 1 页 `practice` + 1 页 `answer`**，17/17 主题
- `question_id` / `answer_to` 用同一字符串；答案页**紧接在练习页下一页**（i+1），102/102
- `question_id` 命名：`q1`（90/102）、语义化命名 `q-outfits`（6）、`q407`（6，用题目数字）
  → **`q1` 是主流；需要在一册里放多题时用语义名**
- `practice` 全部用 `concept` 版式；`answer` 用 `concept`（48）/`summary`（24）/`derivation`（18）

### 6.2 答案怎么不泄露（实测，60 页带公式的练习页）

- 公式里用 `?` 或 `□` 占位：**54/60**；其余 6 页公式只写被操作数（`286 + 137`，连 `=` 都不出现）
  → **练习页公式一律不含结果值**
- 数值泄露检查（本次自动扫描）：取答案页公式的最后一个 `<mn>`，在练习页的 title/lead/takeaway/
  block 文本中做数字边界匹配 → **0 处泄露 / 72 个可比对的版次**
- 练习页 **0/102 带图**（图会直接暴露答案，如「正方形」答页的等边图）
- `review.md` 每册都对此写了单独证据条目，例如
  > "Pages 5-6: … question_id q1 and answer_to q1 are paired, and page 5 does not leak the answer."

### 6.3 反馈机制（cue / takeaway）实际用词

`cue` 是 `takeaway` 的标签（`.takeaway b`，小一号 accent 色），**每页必有**（624/624）。

按 purpose 的高频 cue（zh，n=102 版次的 xiaohongshu 侧）：

| purpose | cue 高频词 | 典型 takeaway 句式 |
|---|---|---|
| `hook` | 目标 / 本页目标 / 先看… / 看方法 | 一句可观测承诺：「说出4种图形的特点」 |
| `explain` | 读一读 / 看进率 / 看数位 / 认名称 / 找不同 | 一句规则：「4条边，4个角。」 |
| `example` | 看进位 / 看步骤 / 跟我做 / 跟着查 | 一句结论 + 依据：「对边相等，4个直角，就是长方形。」 |
| `practice` | **独立试做（30）/ 先试做 / 独立完成 / 独立判断 / 暂停** | **提示方法而非答案**：「先数边，再看角。」 |
| `answer` | **对答案（15）/ 核对 / 核对答案 / 对照检查 / 对一对** | 结论 + 为什么 + 易错补充 |
| `recap` | 查表 / 记住 / 小结 / 下一步 | 可迁移的一句话 |

英文侧同位置：`Goal` / `Read it` / `Check` / `Follow steps` / `Try it` / `Check the answer` / `Remember`。

**判定规则**：`practice` 的 takeaway 必须只给方法、不给结果（实测 102/102 满足）；
`answer` 的 takeaway 必须包含「为什么成立」，而不是只有「等于几」。

### 6.4 答案页的「为什么」深度（实测）

答案页的 block 普遍是 2 步（`derivation`/`summary` 版式），例：
`PRI-G02-S2-C04-002` p5：`个位 13−8=5` / `十位和百位 9−5=4，3−1=2` → 245，takeaway 追加
「245正确；用245+158=403检查」。
`PRI-G02-S1-C03-002` p4 takeaway 曾被评审要求**两项校验都写全**（见 §7.4）：
最终版「5×3+2=17，且2<5，两项检查都通过。」

---

## 7. 与失败面的对照

### 7.1 这批正样本自己修复过什么（实测，17 份 `checkpoint.json`）

| 门禁 | 主题数 | 主题 |
|---|---|---|
| `render_or_consistency`（数字 token 不对齐） | 4 | `PRI-G01-S2-C06-002`、`PRI-G01-S2-C07-001`、`PRI-G02-S1-C06-001`、`PRI-G02-S2-C01-001` |
| `communication`（加权字数超预算） | 1 | `PRI-G02-S1-C03-001`（p8 115.0、p9 112.6 > 110） |
| `math`（P1 数学/语义缺陷） | 4 | `PRI-G02-S1-C03-002`、`PRI-G02-S1-C05-002`、`PRI-G02-S2-C05-001`、`PRI-G02-S2-C06-002` |
| `render`（渲染失败，重跑解决） | 3 | `PRI-G02-S1-C02-003`、`PRI-G02-S2-C02-001`、`PRI-G02-S2-C03-003` |
| 一次通过（round 0） | 5 | `PRI-G02-S1-C02-004`、`PRI-G02-S2-C02-002`、`PRI-G02-S2-C04-001`、`PRI-G02-S2-C04-002`、`PRI-G02-S2-C05-003` |

### 7.2 预算溢出 → 拆页，不缩字（实测）

`PRI-G02-S1-C03-001` 的 7/8/9 乘法表原本 2 页，加权字数 115.0 / 112.6 超过 primary 的 110，
门禁要求 "split, not shrink"，最终拆成 3 页 `summary`（1–3 行 / 4–6 行 / 7–9 行）→ 全册 10 页。
**这是「内容多就拆页」的唯一实测案例，也是本批唯一的 10 页版次。**

### 7.3 后来在失败样本中出现、而这批正样本规避掉的坑

失败面样本：`progress.json` 中 14 个 `repair budget exhausted` 的主题。逐条对照：

| 坑 | 失败样本实例（原文） | 正样本怎样规避 |
|---|---|---|
| **超纲术语**（未定义就用） | `PRI-G01-S2-C06-003` p1：封面用「等腰直角三角形 / right isosceles triangles」，一年级还没讲 | `PRI-G01-S2-C06-002` 全程只说「边/角/直角」，封面 `lead`＝「看边和角，说出4种图形的特点。」不出现任何术语 |
| **量词/条件被译丢** | `PRI-G02-S1-C04-001` p6：「Two sides from one point form an angle」漏掉中文的「**向不同方向**」→ 重合边也能成立 | 17 个正样本的 en 侧对条件词逐一保留：`may`、`about`、`same-size`、`centre or axis`（`PRI-G02-S1-C05-002`、`PRI-G02-S2-C05-001`、`PRI-G02-S2-C06-002` 均为返工后保留） |
| **把「可以」写成「必须」**（过度概括） | `PRI-G02-S1-C02-001`：中文 takeaway「**相同加数才用乘法**」比英文强，暗示只能这样 | 正样本全部用弱断言：「边和角帮我们认图形」「先找总数」「先判断路线」，无一处写成必要条件 |
| **条件句变陈述句 → P0 自相矛盾** | `PRI-G02-S2-C06-001` p6：en「A diagonal fold does not match.」丢了中文「不是对称轴」的条件，与 p3 冲突（P0） | 正样本 recap 只复述已讲过的命题，不引入新断言（`PRI-G02-S2-C05-003` p6 recap 只重复 1kg=1000g 与 2kg500g=2500g） |
| **规则过度外推** | `PRI-G02-S2-C05-001` p3/p7：把「看单位再看指针」套到所有秤，电子秤没有指针 | 最终版拆成两行：「指针秤看指针，电子秤看数字，都要看kg。」 |
| **隐含假设未声明** | `PRI-G02-S2-C05-001` p5：「8个苹果约2千克」缺「同样大小」→ 题目不适定 | 最终版每处都写「**同样大小**的苹果」/ same-size apples（p4/p5/p6/p7 共 4 处） |
| **概念被弱化** | `PRI-G02-S2-C06-002` p3/p6：把旋转说成「固定点」，绕轴旋转（陀螺）不成立 | 最终版统一为「固定中心或轴」/ fixed centre or axis |
| **图中引用不可见的字母** | `PRI-G01-S2-C06-003` p5：文字引用 B/C/A/D，图里全部 `label:false` | 正样本要么全 `label:false` 且文字不提字母（24/24），要么（如 `PRI-G02-S2-C06-002`）用 `A 电梯 / B 风车` 这种**写在 block 标题里的题干标签**，与图无关 |
| **引入图上没有的记号** | `PRI-G02-S1-C04-001` p4：说「O 是顶点」却只有 A/O/B 点标签，没有 ∠AOB | 正样本不在小学册引入符号记号；`PRI-G02-S1-C02-003` 唯一引入的记号「被除数 ÷ 除数 = 商」在同页公式与 block 文本里都有 |
| **乘法的「组数×每组数」顺序** | `PRI-G02-S1-C02-001`：en 把 "3 groups of 4" 写成 4×3，未声明约定 | 正样本 `PRI-G02-S1-C06-001` 只用 `2×3=6`（2 件上衣 ×3 条裤子），并在 lead 里把顺序说出来：「每件上衣配3条裤子，2件上衣就是2个3」 |
| **公式符号未本地化** | `PRI-G02-S1-C03-002`（正样本内，已修）：en 的 MathML mtext 保留中式省略号 `……` | 最终 en 全用 `R`；中文保留 `……`。同一册内 mtext 是唯一允许翻译的节点 |
| **答案理由不完整** | `PRI-G02-S1-C03-002` p4（正样本内，已修）：只说「2<5」不够 | 最终写「5×3+2=17，且2<5，两项检查都通过」 |
| **英文 cue 与学科用语撞车** | `PRI-G02-S1-C03-002` p6（正样本内，已修）：中文 cue「带走」被译成 "Take away"，与减法同词 | 最终改用 "Key idea"；本批英文 recap cue 用 Remember / Recap / Final check |

### 7.4 「P1 → 修复」的全文对照（最有教学价值的两例）

**`PRI-G02-S1-C05-002`（观察圆柱）**
- 评审意见：*"English card 2 lead/takeaway say 'Front, back, side: rectangle' and 'Top: circle' without
  'view'. Read as surface labels, this is false/confusing: the cylinder's lateral surface is curved,
  not a rectangle… Rewrite as 'front/back/side views are rectangles; the top view is a circle'."*
- 修复后：lead `'Upright cylinder. The front, back and side views are rectangles; the top view is a circle.'`
- 教学点：**「看」这个动作不能省**——省掉 "view" 就把「视图」变成了「面」。

**`PRI-G02-S2-C05-001`（认识千克）**
- 评审意见：*"…generalizes 'check the unit, then the pointer' to all scales, but …a digital scale has
  no pointer"* + *"Without '同样大小的苹果/照这样计算' … the question is underdetermined."*
- 修复后：p3 takeaway `'指针秤看指针，电子秤看数字，都要看kg。'`；
  p5 lead `'4个同样大小的苹果约重1千克，8个同样大小的苹果约重多少千克？'`
- 教学点：**「分组估算」的前提是「同样大小」，不写就是错题**。

---

## 8. 证据不足 / 需进一步采样

| # | 缺口 | 现状 | 需要什么 |
|---|---|---|---|
| 1 | **summary / comparison / cover 的容量上限** | slack 还有 2.5–5.8 行，样本未探到顶；表中的 max 只是下界 | 再采 20+ 个用满 summary（3 行以上正文）与个位数 block 的版次 |
| 2 | **H2（block.title）真实上限** | 456 个实例全 1 行，实测最大 5 汉字；上限属推算（约 19 汉字/行） | 主动造 8–12 字 H2 的样本，看换行/溢出在哪里 |
| 3 | **`倍` / `向不同方向` 的英文写法** | 这 17 个主题里 **0 次出现**。目标写法来自失败面评审意见，不是正样本用法 | 等 `PRI-G02-S1-C02-005`（倍）通过后回收 |
| 4 | **visual 版式的上限** | 只有 30 页（2 个主题），en slack 0.40 行已很近，但样本太窄 | 更多带图主题 |
| 5 | **视觉质量** | 102/102 `visual=pending`（`VISUAL_SKIPPED`），无人工评审 | 人工过一遍 PNG；本报告不应被引作视觉结论 |
| 6 | **平台维度** | douyin/wechat 与 xiaohongshu **内容完全相同**（`check_variants.py` 强制同语言文字一致），差异只在页脚品牌；所以本报告的容量结论对三平台通用，**但「平台差异」本身未被测试** | 若将来允许平台差异化，需重新采样 |
| 7 | **超长 lean 的出处** | `PRI-G02-S2-C05-001` en p7 takeaway 5.2 行、`PRI-G02-S2-C01-001` en p7 5.2 行等已接近上限，但上限值本身未被探到 | 同上 |
| 8 | **本批次状态口径** | 任务给的是 17 个；`scripts/state/bundle-v2/progress.json` 当前已报 `VISUAL_SKIPPED: 19`（流水线仍在跑，新增 `PRI-G03-S1-C02-001`、`PRI-G03-S1-C02-003` 有 6 个版次资产） | 本报告严格按指定的 17 个采样；如需覆盖 19 个需重跑脚本 |
| 9 | **cue 的英文一致性** | 同一语义有 5 种译法（Try it / Try it yourself / Try alone / Work alone / Decide alone） | 若要写「cue 词典」，需先决定是否值得统一 |

---

## 9. 交付物清单

| 文件 | 内容 |
|---|---|
| `README.md` | 本报告 |
| `rules.md` | 可直接嵌入生成 prompt 的规则清单（每条一句、可判定、带样本数） |
| `metrics.json` | 机器可读统计：`sample` / `structure` / `capacity` / `figures` / `bilingual` / `diagnostics` / `blockTitleVocabZh` / `cueVocab` / `variants`（102 条逐卡明细）/ `renderedCapacity`（行数与富余高度） |
| `capacity.json` | 624 张卡片的逐元素行数、字号、宽高、富余高度原始记录 |
| `collect_metrics.py` | 内容 + manifest 统计脚本（只读） |
| `measure_capacity.py` | 无头 Chromium 渲染测量脚本（只读） |
