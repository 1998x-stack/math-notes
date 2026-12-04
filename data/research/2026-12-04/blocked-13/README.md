# repair-budget BLOCKED 主题失败证据与修复指令集（2026-12-04）

对象：pi 生产流水线（PID 47903，`python -m scripts.cli run --all --sync --concurrency 2`）中
`error='repair budget exhausted; see checkpoint and logs'` 的主题。
本报告只使用**真实文件证据**（checkpoint / math-review / reviews 缓存 / png manifest / sqlite 只读查询）。
本次工作**没有**停止或重启流水线，**没有** commit/push/branch，**没有**修改 `notes/**`、`scripts/**`、
`data/topics/**`、`.pi/skills/**`、`.claude/skills/**`，**没有**删除任何 state 文件。

---

## 0. 摘要（先看这 8 条）

1. **清单里是 13 个，实际有 14 个**。`jobs.sqlite3` 中 `repair budget exhausted` 共 **14** 行，
   任务书清单外还有 `PRI-G02-S2-C07-001`（见 `topics/_PRI-G02-S2-C07-001.md`）。
2. **任务书的粗分类与实测不一致，需要更正**。真实"最后一个失败门禁"分布是：
   `math=6`、`communication=3`、`render_or_consistency(parity)=3`、`render=1`、`schema=1`（14 个口径）。
   任务书把 C02-002 / C06-001 归为"版式溢出+语言问题"、把 C02-001 归为"版式溢出"，
   实测这三者分别是 **纯通信预算超限**、**纯通信预算超限**、**版式完全 PASS 且只有文本问题**。
3. **7 / 14 个草稿从未被数学评审过**。`scripts/workflow.py` 的门禁是**串行**的
   （`validate_bundle` → `communication_preflight` → `math_review` → 六版渲染+浏览器审计 → 视觉），
   前面任何一道不过，后面（含数学评审）就不会发生。这些主题的 `math-review.json` 是**更早草稿**的结论，
   按当前 bundle 摘要重算，`reviews/` 里**不存在**对应缓存（复现命令见 §1）。
4. **11 / 14 个草稿存在真实的版式溢出，而且从未出现在任何 feedback 里**。用流水线自带 Chromium
   逐页实测：**87 条** `block child overflow` 记录、**7 条** `outside editorial frame`（正文跑出编辑框）、
   **2 条** `horizontal overflow: math`（公式横向出框）。原因见第 3 条：render 门禁排在最后，
   13 个里只有 1 个（C04-003）曾经走到那里。
5. **存在两处"门禁互相矛盾"，即无论模型怎么写都不可能同时满足**（均已实测）：
   - `numeric_tokens` 的**顺序**要求 vs 数学评审要求的英文语序（`15是5的3倍` vs `15 is 3 times as many as 5`）；
   - `numeric_tokens` 把英文复合形容词 `5-minute` 的连字符**当成减号**（C03-002）。
6. **数学评审本身在摆动**：76 次数学评审、14 个主题里有 **7 个出现过 pass↔needs_fix 反复**，共 **18 次翻转**
   （C04-001 9 轮里 4 次翻转、2 次 pass；C04-003 7 轮里 3 次翻转）。issue 条数不单调下降，
   例如 C02-005 的条数序列是 `2,4,1,4,4,4,5,3`。
7. **能靠一行改动收口的有 4 个**（已验证到"确定性门禁全绿"）：`C04-003`、`C02-002`、`C02-001`、`C07-001`。
   其余 9 个必须改动页面结构（拆卡/删块），**不是改字能解决的**。
8. 全部可执行改动已落成**流水线原生 patch 格式**放在 `patches/<KEY>.json`，
   并附实测日志 `patches/verification-log.txt`；重放命令见 §7.0。

---

## 1. 证据位置、复现方法与两个环境坑

### 1.1 证据
| 内容 | 路径 |
|---|---|
| 队列真值（只读 sqlite） | `scripts/state/bundle-v2/jobs.sqlite3` → 表 `jobs(key,status,attempts,error,packet,fingerprint,…)` |
| 每主题最后一轮草稿 + 最后一道门禁的反馈 | `scripts/state/bundle-v2/work/<KEY>/<FP>/checkpoint.json`（`round`、`previous`、`feedback`） |
| 当前草稿的数学评审（若评审过） | 同目录 `math-review.json` + `reviews/review_math-<sha256>.json` |
| 已渲染的 edition | 同目录 `ready/<variant>/{content.json,note.html,png/manifest.json,png/*.png}` |
| 本报告的证据快照 | `evidence.json`（逐主题门禁/页数/评审是否覆盖/版式实测/溢出明细） |
| 原始扫描结果 | `raw/sweep2.json`、`raw/ov.txt` |

### 1.2 关键：流水线用的是 `scripts/.venv/bin/python`
`ps -o command -p 47903` 显示解释器是 Homebrew CPython 3.12.15；`lsof -p 47903` 显示实际
site-packages 是 **`scripts/.venv/lib/python3.12/site-packages`**（`jsonschema 4.26`、`Pillow`、`playwright` 都在这里）。
`/opt/homebrew/bin/python3.12` 与 `/opt/homebrew/bin/python3.9` 都**缺少** jsonschema/playwright，直接用会得到假结论。

**还有一处 0.1 的坑**：`communication.py:weight()` 对 ASCII 逐字累加 `0.55`。
CPython **3.12 的 `sum()` 使用补偿求和**，3.9 不用，所以同一段文本
`weighted_chars` 会相差 0.1（例：C06-001 en p2 = **139.2**(3.12) vs 139.1(3.9)）。
复现门禁必须用 `scripts/.venv/bin/python`，否则会得出"checkpoint 记录与现在不一致"的错误结论。

### 1.3 重放工具（`harness/`）
| 脚本 | 用途 |
|---|---|
| `harness/verify.py` | 库：读 checkpoint 草稿、套用 patch、跑 schema/parity/communication/build+export |
| `harness/replay.py` | 一条命令重放某主题全部确定性门禁（可带 patch） |
| `harness/render_nocomm.py` | 绕过 `build.py` 内置的通信门禁生成 note.html，**只用于测量版式**（通信门禁已失败时也要能看到版式真值） |
| `harness/overflow.py` | 用真实 Chromium 逐块打印溢出像素、容器高、子元素高 |

```bash
cd /Users/x/Desktop/codes/math-notes
# 只看现状
scripts/.venv/bin/python data/research/2026-12-04/blocked-13/harness/replay.py PRI-G02-S1-C04-003
# 套用建议 patch 后对比
scripts/.venv/bin/python data/research/2026-12-04/blocked-13/harness/replay.py \
    PRI-G02-S1-C04-003 data/research/2026-12-04/blocked-13/patches/PRI-G02-S1-C04-003.json
```

`replay.py` **不重放数学评审**（需要模型调用）。数学结论一律引用 `reviews/` 里的真实缓存或 `math-review.json`，
没有缓存的主题一律标注"当前草稿未知"，不做推断。

---

## 2. 13 个主题的分类表（按真实门禁归因）

约定：`页` = checkpoint 草稿的卡数；`已渲染` = `ready/` 下实际存在的 variant（六槽应为
`xhs-zh-cn / douyin-zh-cn / wechat-zh-cn / xhs-en / douyin-en / wechat-en`）；
`草稿被审` = 用当前 bundle 摘要能否命中 `reviews/review_math-*.json`。

| # | KEY | 页 | 已渲染 | 最后门禁 | 草稿被审 | 真实性质 | 版式真值 | 收口难度 |
|---|---|---|---|---|---|---|---|---|
| 1 | PRI-G01-S2-C06-001 | 6 | 0/6 | communication(en) | ✗ | 通信预算超 4.2 | 双语言 p2/p5 块溢出 | 需拆卡 |
| 2 | PRI-G01-S2-C06-003 | 6 | 0/6 | math(2×P1) | ✓ | 超前术语 + 图文指称 | 双语言 p3/p5 严重溢出 | 需拆卡 |
| 3 | PRI-G02-S1-C02-001 | 5 | 1/6 | math(3×P1) | ✓ | 覆盖度 + 中文"才" + en 语序 | **PASS** | 一行 + 整包补 1 页 |
| 4 | PRI-G02-S1-C02-002 | 9 | 0/6 | communication(en) | ✗ | 通信预算超 2.6 | **PASS** | **一行即可** |
| 5 | PRI-G02-S1-C02-005 | 6 | 0/6 | math(3×P1) | ✓ | en「repeated N times」 | p3 块溢出（en 容器 42px） | 门禁矛盾，需裁定 |
| 6 | PRI-G02-S1-C04-001 | 6 | 1/6 | math(2×P1) | ✓ | 记号 ∠AOB + 漏"向不同方向" | 双语言 4/6 页溢出 | 需拆卡 |
| 7 | PRI-G02-S1-C04-002 | 5 | 1/6 | parity | ✗ | en caption 多了 `=` | 双语言 3/5 页溢出 | 一行 + 拆卡 |
| 8 | PRI-G02-S1-C04-003 | 5 | 4/6 | render(xhs-en p2) | ✓ **pass** | **纯版式**（任务书判定成立） | 仅 en p2 | **一行即可** |
| 9 | PRI-G02-S1-C05-001 | 5 | 1/6 | math(1×P1) | ✓ | en 丢"地图左边是西" | 双语言 p2/p3/p4 溢出+出框 | 需拆卡 |
| 10 | PRI-G02-S2-C03-001 | 6 | 0/6 | communication(en) | ✗ | 通信预算超 13.0 | 公式横向出框 + 42px 容器 | 需拆卡 |
| 11 | PRI-G02-S2-C03-002 | 5 | 1/6 | parity | ✗ | `5-minute` 连字符被当减号 | 双语言 p2/p3 溢出 | 门禁缺陷 |
| 12 | PRI-G02-S2-C05-002 | 6 | 0/6 | schema(goal>120) | ✗ | 英文 goal 144 字符 | 双语言 p2/p3 溢出 | **一行** + 拆卡 |
| 13 | PRI-G02-S2-C06-001 | 6 | 1/6 | math(**P0**) | ✓ | 跨页自相矛盾（成立） | en p2 容器 42px | 一行 + 拆卡 |
| 附 | PRI-G02-S2-C07-001 | 6 | 0/6 | parity | ✗ | token 顺序 + 多 `×` | **PASS** | **一行即可** |

对照任务书粗分类的结论：
- 「纯版式溢出、数学 pass：C04-003」→ **成立**，且我已验证一行标题即可让整份 manifest 转 PASS。
- 「版式溢出 + 语言问题：C02-001, C04-001, C04-002, C05-001, S2-C03-002, S2-C06-001」→
  **只有 C04-001 / C05-001 / S2-C06-001 同时有"语言+版式"**；C02-001 **版式完全没问题**；
  C04-002 与 S2-C03-002 的"语言问题"其实是 **parity 机械规则**（`=` 与连字符），不是语义问题。
- 「纯 zh/en 语义或数学 P1、版式无错：C06-001, C06-003, C02-002, C02-005, S2-C03-001」→
  **全部反了**：这 5 个都有实测版式溢出；其中 C06-001 / C02-002 / S2-C03-001 卡在**通信预算**而非语义，
  C06-003 / C02-005 才是数学 P1。
- 「含 P0：S2-C06-001（页 6 与页 3 冲突）」→ **成立**，几何已复核（见 `topics/PRI-G02-S2-C06-001.md`）。

---

## 3. 版式容量实测：为什么"改字"改不出来

### 3.1 卡片纵向账本（实测，1080×1440，`content` 内容框 = 1200.5px）
`.content` 是一个固定高度的网格，行高分配是：
`H1(auto) + lead(auto) + figure(fixed) + .blocks(残余) + takeaway(auto) + 4×26 gap + 64 padding`。
**`.blocks` 拿到的是"残余高度"**，而一个块（H2 + P）最少需要：

| 组成 | 高（px） |
|---|---|
| `H2`（48px 字号，1 行） | 63.4 |
| `P`（48px 字号，1 行） | 68.2 |
| 一个块合计（1 行标题 + 1 行正文） | **≈131.6** |
| `P` 每多 1 行 | +68.2 |

### 3.2 实测到的块容器高度分布（87 条溢出记录）
`blockH=42` 出现 **26 次**——这是网格能给的最小轨道，意味着容器已塌陷；
其余依次为 73(4)、44(4)、69.7(4)、94.2(3)、114.9(2)、55.2(2)、57.2(2)、79.9(2)、147.5(2)、77.9(2)…

典型（`raw/ov.txt` 原文）：

```
PRI-G02-S1-C05-001 zh-CN p3 derivation H2 ovY=41.4 blockH=42.0 childH=63.4 | 已知
PRI-G02-S1-C05-001 zh-CN p3 derivation P  ovY=119.5 blockH=42.0 childH=68.2 | 小明面向东。
PRI-G02-S2-C05-002 zh-CN p3 concept  H2 ovY=41.4 blockH=42.0 childH=63.4 | 算一算
PRI-G02-S2-C03-001 en    p4 visual  P  ovY=119.5 blockH=42.0 childH=68.2 | 12 to 3 is 3 big divisions.
PRI-G01-S2-C06-003 en    p3 derivation H2 ovY=28.2 blockH=55.2 childH=63.4 | How
```

**结论（可复用的硬约束）**：只要一张内页同时有 `figure`（svg 约 430px）和 **2 个 block**，
CSS 只会给每个块 42–73px，而每个块最少要 131.6px → **必然 FAIL，修剪文字不可能救**。
本批 11 个主题里有 6 个属于这种"图 + 2 块"的页面（C05-001 p3、C03-001 p4/p6、C05-002 p3、
C06-003 p3/p5、C04-001 p6、C04-002 p3）。

### 3.3 换 layout 无效（已实测）
对 C06-001 p2 分别试 `concept / methods / summary / derivation / visual / map` 六种 layout，
`.block` 行高仍取残余值，manifest 报错完全相同（`block child overflow: P`）。**layout 不是容量旋钮。**

### 3.4 英文比中文"更占地方"，但预算只多 25
`communication.py` 的中文内页预算 110、英文 135（`profile['english']` 给 +25）。
实测同页英文行数常见是中文的 1.5–2 倍：

| 主题·页 | zh 加权/预算 | en 加权/预算 | 结果 |
|---|---|---|---|
| C06-001 p2 | 92.8 / 110 | 139.2 / 135 | en 超 4.2 |
| C02-002 p1 | 72.2 / 80 | 107.6 / 105 | en 超 2.6 |
| C03-001 p3 | 85.3 / 110 | 148.0 / 135 | en 超 13.0 |
| C03-002 p3 | 79.0 / 110 | 148.5 / 135 | en 超 13.5 |

---

## 4. 失败根因分布统计（任务书口径，逐类计数 + 例证）

样本 = 14 个主题（13 + C07-001）。一个主题可能落在多类，故总数 > 14。

| 根因 | 主题数 | 例证（真实文件） |
|---|---|---|
| **A. zh/en 语义不等价** | **7** | C02-005 `15 is 5 repeated 3 times`（丢掉倍数比较）；C05-001 en 丢 `地图上的左边却是西`；C04-001 en 丢 `向不同方向`；C06-003 封面 `等腰直角三角形` vs 正文条件；S2-C06-001 en 丢掉条件句；C02-001 中文 `才` 把条件说成必要条件；C02-002 `6 is hardest` → `6 needs extra practice` |
| **B. 图中信息与答案不匹配** | **4** | ① `label:false` 却引用字母：C06-003 p5 en `B, C: … A, D …`（p5 全部点 `label:false`）；② 记号未出现：C04-001 p4 `中间的 O 是顶点` 而画面无 `∠AOB`；③ 角度太接近直角：C04-002 p4 ∠P≈87.6°，与 90° 只差 2.4°（评审两轮相反意见）；④ 方位只写在文字里：C06-001 p2 图形 4 个形状全无标签，方位映射只在 lead |
| **C. 版式容量溢出** | **11** | 87 条块溢出 / 7 条 `outside editorial frame` / 2 条 `horizontal overflow`；详见 §3 |
| **D. 超纲或前置未定义** | **4** | C06-003 p1 `等腰直角三角形`（一年级）；C04-002 p2 `直角=90°`；C04-001 `∠AOB` / `∠CPD` 记号；S2-C06-001 `diagonal`（二年级） |
| **E. 跨页矛盾（P0）** | **1（现存）** | S2-C06-001：en p6 `A diagonal fold does not match.` 与 p3 `两条对角线折：沿对角线折，两边也完全重合。` 冲突；另有 8 次历史 P0（C06-003×2、C04-003、C04-002×2、C05-001、S2-C03-002×2、C02-005）在后续轮次被修掉，说明 P0 不是瓶颈 |
| **F. 门禁自相矛盾（新发现）** | **2** | C02-005（token 顺序 vs 英文语序）、C03-002（`5-minute` 的连字符被判为减号） |
| **G. 机械超限（非语义）** | **3** | C02-002（107.6/105）、S2-C05-002（goal 144 > 120）、C06-001（139.2/135） |

---

## 5. 为什么 8 轮修复不收敛（用 round/issue 数量做证据）

### 5.1 `round=9` 的真实含义
`scripts/workflow.py:execute` 的循环是 `while state["round"]<=c["repair_rounds"]`（`repair_rounds=8`），
所以 13 个主题都跑了 **9 轮完整"生成→门禁→失败→把草稿存为 previous"**。
`checkpoint.json` 只保留**最后一份草稿 + 最后一道门禁的反馈**，`round` 单调加 1，与是否接近通过无关。

### 5.2 反馈带宽 = 1：一次只告诉模型"最后一道门"
每轮 `feedback` 只有一条（`{"gate": …, "edition": …, "error"/"details"/"review"}`），
前面的门禁一旦变绿，下一道门禁才会第一次暴露。于是"发现门禁"本身就是预算消耗：

| 主题 | 第 1 次撞到 render 门禁的轮次 | 说明 |
|---|---|---|
| C04-003 | 第 9 轮（最后一轮）才第一次进 render | 之前 8 轮全在 schema/comm/math 上打转 |
| 其余 12 个 | **从未进 render** | 所以 11 个主题的版式缺陷至今**没有任何一轮看见过** |

配合 §3.2 的硬约束：这 11 个主题即使把文字全部改对，也会在第 10 轮撞上一个从未出现的门禁，
而 `repair_rounds` 已经用尽。**这就是"8 轮不收敛"的第一机制原因。**

### 5.3 数学评审在摆动（同一份草稿的两个版本之间反复）
76 次数学评审，7 个主题出现 pass↔needs_fix 翻转，共 18 次。原始证据（`reviews/` 按 mtime 排序，
`P`=pass、`N`=needs_fix）：

```
C02-001  n=7  P N P P P P N     flips=3  issues=[0,1,0,0,0,0,3]
C04-001  n=9  N N P N N N P N N flips=4  issues=[2,2,0,5,4,1,0,3,2]
C04-002  n=7  N N P N N N N     flips=2  issues=[4,1,0,3,4,1,4]
C04-003  n=7  N P N N N N P     flips=3  issues=[1,0,3,1,3,4,0]
C05-001  n=7  N N P N N N N     flips=2  issues=[1,1,0,3,2,3,1]
C02-005  n=8  N N N N N N N N   flips=0  issues=[2,4,1,4,4,4,5,3]
S2-C06-001 n=7 N N N N P N N    flips=2  issues=[4,1,2,1,1,2,1]
C03-002  n=4  N P N N           flips=2  issues=[3,0,2,2]
```

C04-001 的 issue 条数序列 `2,2,0,5,4,1,0,3,2` 最能说明问题：**降到 0 之后又涨回 5**，
因为每次修复都会改动其它页面，评审随后在新页面上发现新问题。
C02-001 的 rev2 只提 1 条（练习页重复给出算式），修完后连续 4 轮 pass，第 7 轮又冒出 3 条新的
（"要不要写乘号读音"、"中文『才』"、"en 加数在前"）——**这是一条被搁置的老问题在草稿其他部分被改动后重新浮出**。

### 5.4 整包单 verdict：一处不过，全包重来
`math_review` 与 `validate_bundle` 都是**对 zh+en 双语整包**给一个 verdict，
`render` 是**逐 edition** 但按顺序 `for e in editions`，第一个失败就 `break`。
所以：修 A 页 → B 页坏 → 整包重生成 → 又回 A 页。**改动没有原子性，也没有"已修 list"。**

### 5.5 两处硬矛盾（§4-F）让某些主题在数学上"无解"
以 C02-005 为例（实测）：

```
对照组 1  zh: "15是5的3倍。"            tokens 内 5 在 3 之前
对照组 2  en: "15 is 3 times as many as 5."  → parity FAIL
          {"path":"/cards/1/lead","expected":["3","5","15","15","5","3"],
                                    "actual":["3","5","15","15","3","5"]}
对照组 3  en: "15 is 5 times 3."        → parity OK（但语义正是评审 rev4/rev5 禁止的倒装）
```
即：**评审要的英文与 parity 允许的英文没有交集**。C03-002 同理（`5-minute` → `5`,`-` 两个 token）。

---

## 6. 按"一次改动能同时解决多少 issue"排序：最高杠杆 5 条

| # | 改动 | 一次解决 | 证据/位置 | 属谁 |
|---|---|---|---|---|
| 1 | **把 render（浏览器审计）提前，或让每轮 feedback 同时携带全部确定性门禁的错误** | 11 个主题的"盲区"，即最多 87 条块溢出 + 7 条出框记录一次性可见 | §5.2；`scripts/workflow.py` 中 `communication_preflight` → `math_review` → render 的顺序 | 流水线（`scripts/**`，需 owner 授权） |
| 2 | **`.block` 容器按内容撑开（或在校验阶段给出 `blockH` 预算并拒绝"图+2 块"）** | 26 条 `blockH=42` 记录 + 6 个主题的"图+2 块"死局 | §3.2；`.pi/skills/math-note-design/assets/card.css` + `scripts/workflow.py` 的 render 前置校验 | Skill/流水线 |
| 3 | **`numeric_tokens` 对纯文本字段改为多重集比较（去掉顺序敏感）** | C02-005（3 条 issue 全部）、C03-002（2 处 parity）、C07-001（2 处 parity） | §5.5、`scripts/bundle.py:numeric_tokens` + `structural()` | 流水线（架构裁定） |
| 4 | **英文内页预算 135 → 160（+25 → +50）** | C02-002（差 2.6）、C06-001（差 4.2）、S2-C03-001（差 13.0）三个**纯通信**主题一次全过 | §3.4；`communication.py` 的 `limit += 25 if profile['english']` | Skill（`profiles.json`/`communication.py`） |
| 5 | **评审需回填"上一轮 issue 是否已解决"，并对同一草稿做稳定性校验** | 7 个主题的 18 次 pass↔fail 翻转、C04-001 那种 `0 → 5` 的回涨 | §5.3；`scripts/prompts/*` review 提示词 | 流水线（prompt） |

> 前 4 条都在 `scripts/**` 或 `.pi/skills/**` 内，**本次任务明令禁止修改**，
> 所以下面 §7 的指令集只做**内容层**修复；机制层改动单独列为"需要用户拍板"（§8）。

---

## 7. 可直接交给 Codex 的修复指令段

### 7.0 通用执行约定（先读）
1. 一律用 `scripts/.venv/bin/python`，不要用 `python3`（§1.2：3.9 会让加权字符差 0.1，还会缺 jsonschema/playwright）。
2. 改动**只**落在 `scripts/state/bundle-v2/work/<KEY>/<FP>/checkpoint.json` 的 `previous`（`zh-CN`/`en` 两个 deck）；
   `patches/<KEY>.json` 是**流水线原生 patch 格式**（`{"op":"replace","path":"/lang/cards/N[/blocks/M]/field","value":"…"}`），
   与 `scripts/bundle.py:resolve_generation` 允许的路径/字段完全一致（`add` 也不行新增 block/card）。
3. **每改一处就跑一次重放**，不要把多个未验证的改动攒在一起：
   ```bash
   scripts/.venv/bin/python data/research/2026-12-04/blocked-13/harness/replay.py <KEY> <patches>/<KEY>.json
   ```
   期望：`schema : OK`、`parity : OK`、`comm : zh-CN/en PASS`、`layout <lang>: manifest PASS`。
4. **中文与英文必须同步改**（parity 要求两侧每个文本字段的数字/运算符 token 序列完全相同）。
   `patches/` 里的每一份都已成对给出。
5. 已实测的收口状态（`patches/verification-log.txt`）：

   | KEY | schema | parity | comm | layout zh | layout en |
   |---|---|---|---|---|---|
   | C02-001 | OK | OK | PASS | **PASS** | **PASS** |
   | C02-002 | OK | OK | PASS | **PASS** | **PASS** |
   | C04-003 | OK | OK | PASS | **PASS** | **PASS** |
   | C07-001 | OK | OK | PASS | **PASS** | **PASS** |
   | C06-001 | OK | OK | PASS | FAIL | FAIL |
   | C06-003 | OK | OK | PASS | FAIL | FAIL |
   | C04-001 | OK | OK | PASS | FAIL | FAIL |
   | C04-002 | OK | OK | PASS | FAIL | FAIL |
   | C05-001 | OK | OK | PASS | FAIL | FAIL |
   | S2-C03-001 | OK | OK | PASS | FAIL | FAIL |
   | S2-C03-002 | OK | OK | FAIL(147.4) | FAIL | — |
   | C02-005 | OK | OK | PASS | FAIL | FAIL |
   | S2-C05-002 | OK | OK | PASS | FAIL | FAIL |
   | S2-C06-001 | OK | OK | PASS | FAIL | FAIL |

### 7.1 第一组：只差一行，改完即可重跑（4 个）

**① PRI-G02-S1-C04-003（数学已 pass，仅版式）** —— 最优先，风险最低。
```json
[{"op":"replace","path":"/en/cards/1/title","value":"Right angle benchmark"}]
```
- 原因：en p2 `concept` 卡 H1 若占 2 行（+87.4px）就把 `.blocks` 挤到 83.2px，而块需要 131.6px。
- 实测：`A right angle benchmark`/`Right angle: benchmark`/`The right angle benchmark` 全部仍 2 行 FAIL；
  **`Right angle benchmark`（21 字符）是唯一能单行通过的值**，整份 manifest 5 页 `errors=[]`。
- 验证：`replay.py PRI-G02-S1-C04-003 patches/PRI-G02-S1-C04-003.json` → `layout en: manifest PASS`。

**② PRI-G02-S1-C02-002（9 页，卡在通信预算 107.6/105）**
```json
[{"op":"replace","path":"/en/cards/0/blocks/0/text","value":"Order: 2, 5, 4, 3, 6; practise the 6 table more."}]
```
- 实测：`give the 6 table extra practice.` → 107.6 仍超；`the 6 table needs extra practice.` → 108.2 更差；
  **只有上面这一句能过（104.9/105，余量 0.1）**。
- 注意：这一句同时消掉了 rev5 指出的 `practise 6 more` 歧义（`6` → `the 6 table`）。
- 验证：`replay.py PRI-G02-S1-C02-002 patches/…` → 两侧 `manifest PASS`。

**③ PRI-G02-S2-C07-001（清单外，parity 2 处）**
```json
[{"op":"replace","path":"/en/cards/2/blocks/0/text","value":"Draw 3 squares for 6 batteries. The scale is 0, 2, 4, 6."},
 {"op":"replace","path":"/en/cards/3/blocks/0/text","value":"2 squares are 10; 3 squares are 15. Count the squares, then multiply by 5."}]
```
- 原因：token 顺序 `6,3,…` vs `3,6,…`；以及 `× 5` 多出一个 `×` token。
- 验证：`parity OK`、两侧 `manifest PASS`。

**④ PRI-G02-S1-C02-001（版式已 PASS，只差一条可 patch 的语义）**
```json
[{"op":"replace","path":"/zh-CN/cards/0/takeaway","value":"求几个相同加数的和，可以用乘法。"}]
```
- 这一条对应评审第 2 条（中文 `才` 把必要条件的断言过强）。**另外两条（乘号读音/一般式、en 加数在前）
  需要新增 block/卡，patch 做不到**，见 §7.3。

### 7.2 第二组：一行可修，但同一主题还有结构性版式（8 个）
下面每条都**已验证到 schema/parity/comm 全绿**，改完这些"确定性文字门禁"就干净了；
但 render 门禁仍会失败，必须配合 §7.4 的拆卡。

| KEY | patch 文件 | 改了什么 | 剩余版式（实测） |
|---|---|---|---|
| PRI-G02-S1-C04-002 | `patches/PRI-G02-S1-C04-002.json` | en p2 caption 去掉 `=`：`∟ = right angle. …` → `The ∟ mark means a right angle; the set square sides match.` | zh p2 +141.8 / p3 +60.6×2；en p2 +129.9 / p3 +54.6,+122.8 / p4 +13.4 |
| PRI-G02-S2-C05-002 | `patches/PRI-G02-S2-C05-002.json` | en goal 144→103 字符，token 仍为 `2,1,4` | zh p2 +59.6×2 / p3 +41.4,+119.5；en p2、p3 同样溢出（goal 修好后实测） |
| PRI-G02-S2-C06-001 | `patches/PRI-G02-S2-C06-001.json` | **P0**：en p6 `A diagonal fold does not match.` → `If a diagonal fold does not match, it is not a line of symmetry.`；并顺手限定 p5 `For this rectangle, …` | zh p2 +7.2；en p2 容器 42px（需删块） |
| PRI-G02-S1-C04-001 | `patches/PRI-G02-S1-C04-001.json` | p4 去掉「中间的 O 是顶点」改 `O is the vertex; OA and OB are the two sides.` / zh 补「向不同方向」；en p6 takeaway 补 `in different directions` | zh p2 +22 / p4 +84.2 / p5 +5.5,+83.6 / p6 +41.4,+119.5；en p2 +143.5 / p4 +137.5 / p5 +67.4 / p6 +67.4 |
| PRI-G02-S1-C05-001 | `patches/PRI-G02-S1-C05-001.json` | en p3 lead 补 `on the map, left is west`；块改 `Body-left: …`；**同时裁 zh/en p3 caption**（不裁会把 en p3 推到 141.9 > 135） | zh p2 +19.6,+97.8 / p3 +41.4,+119.5（+出框）/ p4 +14；en p2 +13.7,+91.8 / p3 同 / p4 +70.3 |
| PRI-G02-S2-C03-001 | `patches/PRI-G02-S2-C03-001.json` | en p3 三处压缩（148.0→124.9）；token `1,1`/`1,5` 不变 | zh p3 **`horizontal overflow: DIV/math`** + p4/p6 42px；en p3 +5.9 + p4/p6 42px +出框 |
| PRI-G01-S2-C06-001 | `patches/PRI-G01-S2-C06-001.json` | zh/en p2 块各删一个「4个角」（en 139.2→134.8，zh 同步改以保 token `4,4,4,3,3`） | zh p2 +73.7 / p5 +5.6；en p2 +122.7 / p5 +119.8 |
| PRI-G02-S2-C03-002 | `patches/PRI-G02-S2-C03-002.json` | en p3 把 `5-minute` 改成 `5 minute`（连续字符 `5-` 被 `numeric_tokens` 当减号）→ **parity 转绿** | zh p2 +43.9 / p3 +43.9；en p2 +5.7,+142 / p3 +117.6,+253.9（含出框） |

> S2-C03-002 **只完成了 parity 一半**：`5 minute` 去掉连字符后 en p3 仍 147.4 > 135（实测）。
> 还需按 §5.2 再压缩 minute-hand 块 ≈23 个 ASCII 字符（token 须保持 `1,5,1,6,8,06,8,06`），见该主题 md。

### 7.2b 半可修的一个主题（PRI-G02-S1-C02-005）
3 条 issue 里 **只有第 3 条（en p6 takeaway 语法）可以修**，已验证（`patches/PRI-G02-S1-C02-005.json`）：
```
/en/cards/5/takeaway: "…how many times as many one number is as another."
  -> "…divide to find how many times one number is as large as another."
schema OK / parity OK / comm zh PASS / en PASS (p6 114.3 < 135)
```
另 2 条（`repeated N times` → `N times as many as`、p5 问句改写）都会**改变数字 token 顺序**被 parity 拒绝
（`/cards/4/title expected ["8","4"] actual ["4","8"]` 实测）。在门禁未放宽前，这两条**没有可执行的文字修法**，
只能走 §8 的裁定（改门禁 or 改中文基准语序）。

### 7.3 第三组：需要"整包重生成"（不可 patch）的 3 处
1. **PRI-G02-S1-C02-001 第 1 条**：源描述要求「× 读作『乘』」「乘数×乘数=积」这一**一般关系**，
   现稿只有一个实例。需要新增一页（建议插在 p3 之后）：
   - zh：title `乘号和名称`；lead `× 读作「乘」。`；block[一般式]：`乘数×乘数=积。例：2×4=8，2和4是乘数，8是积。`
   - en：title `The × sign`；lead `× is read "times".`；block[General form]：`factor × factor = product. Example: 2 × 4 = 8.`
   - 两侧数字 token 均为空，parity 安全；练习/答案相邻关系（q1 在 p4/p5）不受影响。
2. **PRI-G02-S1-C02-001 第 3 条**：en 的「groups-first 文句 + addend-first 算式」需要**明示约定**，
   而公式是 MathML（patch 不能改 MathML）→ 必须整包。建议在 p2 加一句
   `We write the addend first: 4 × 3 means 3 groups of 4.`（不改数学内容，只补约定）。
3. **PRI-G01-S2-C06-003 第 2 条**：en p5 的 `B, C: … A, D …` 要改成
   `At each joined corner 2 small angles make 1 right angle; the 2 original right angles stay.`
   （评审原文建议，token 与 zh 一致 `2,1,2`）——**但 en p5 当前已 133.7/135**，直接替换会升到 146+ > 135，
   必须先在 p5 腾出 ≈13 个加权字符（压 takeaway），而 p5 本身还有 +156.7px 溢出 → 归入 §7.4 一起重排。

### 7.4 第四组：拆卡（9 个主题必做；给出实测容量依据）
规则（由 §3 实测得出，可直接当施工规范）：
- 一张内页**最多 1 个 block**；且该块正文必须**1 行**（zh ≤20 全角字符 / en ≤40 半角字符）。
- 带 `figure` 的内页**不要放 block**（svg 430px 已占 1/3 页）。
- 英文 H1 必须 **1 行**（实测 `concept` 卡 ≤21 半角字符）。
- 每页内容 1200.5px，`lead` 1 行=65.3、2 行=130.5；`takeaway` 2 行≈209.5。

已验证的拆卡样例（C06-001，6→7 卡，两语言 `p2/p3` 都 `errors=[]`，通信 74.8/135 与 115.0/135）：
把 p2 的 `blocks` 移到新的一页（`layout=concept`、`purpose=explain`、无 figure），
p2 只留「figure + lead + takeaway」。其余主题按同一手法处理下面这些页：

| KEY | 必改页（实测溢出 px） | 建议动作 |
|---|---|---|
| PRI-G02-S1-C05-001 | p2（+19.6/+97.8 两块）、p3（42px，含出框）、p4（+14/+70.3） | p2 两块并一块；p3「身体左右 / 地图左右」拆成两页；p4 压 1 行 |
| PRI-G02-S2-C03-001 | p3（公式横向出框）、p4（42px + 出框）、p6（42px + 出框） | p3 公式缩短为 `1大格=5小格=5分钟` / `1 big division = 5 minutes`；p4/p6 各删一个 block |
| PRI-G02-S2-C03-002 | p2（+43.9）、p3（en +117.6/+253.9 出框） | p3 拆成「读时」+「读分」两页；p2 压 1 行 |
| PRI-G02-S2-C05-002 | p2（+59.6×2）、p3（42px） | p2 两块并一块（硬币+花生一句）；p3 删一块 |
| PRI-G02-S1-C04-001 | p2（+143.5 en）、p4（+84.2/+137.5）、p5（+83.6 en +67.4）、p6（42px） | p6 删块或删图；p4 两块并一块 |
| PRI-G02-S1-C04-002 | p2（+141.8/+129.9）、p3（+60.6×2） | p2 压 1 行；p3 两块并一块 |
| PRI-G01-S2-C06-001 | p2（+73.7/+122.7）、p5（+5.6/+119.8） | 按上面的 7 卡样例拆；p5 压 1 行 |
| PRI-G01-S2-C06-003 | p3（+115.7/+174.5）、p5（+114.7/+156.7） | p3/p5 各删一块（图已足够） |
| PRI-G02-S2-C06-001 | en p2（42px） | p2 删块（把「沿一条直线对折…」并进 lead） |

### 7.5 改完之后怎么让流水线重跑（需要 owner 批准的动作）
现状：`checkpoint.round=9` 已经大于 `repair_rounds=8`，所以
`python -m scripts.cli retry --key <KEY>`（`scripts/queue_db.py:retry`，只把状态改回 PENDING）
**会立刻再次 BLOCKED**，因为 `while state["round"]<=8` 直接为假。可行路径只有三条：

1. **（推荐）改草稿 + 让 round 归零，再 retry**：把上面 patch 应用到 `checkpoint.json` 的 `previous`，
   并把 `round` 置 `0`、`candidate` 置 `null`、`feedback` 置 `null`，然后
   `scripts/.venv/bin/python -m scripts.cli retry --key <KEY>`。
   ⚠️ 这会写 `scripts/state/**`，**必须 owner 明确授权**；本次任务禁止我执行。
2. `retry --restart`：会 `require_empty` 并归档整个 work 目录，**草稿会被丢弃**，等于从零重来 → 对本次修复无用。
3. 脱离流水线手工定稿：把修好的 deck 渲染后落到
   `notes/<stage>/<track>/<unit>/<ID>/<lang>/<platform>/`，`publication.json` 的 `status` 只能写
   `reviewing`/`draft`，并按 `AGENTS.md` 补 `review.md`：**不能标 published**（无人审）。

---

## 8. 需要用户拍板的主题清单（8 个）

| KEY | 拍板事项 | 为什么模型不能自决 |
|---|---|---|
| PRI-G01-S2-C06-001 | ① 一年级是否引入「正方形是特殊的长方形」等正式性质（rev2 要求加、rev3 判超纲）；② 是否接受 6→7 卡 | 两条评审意见方向相反；页数是产品决策 |
| PRI-G01-S2-C06-003 | ① 一年级是否允许「等腰直角三角形」这个名词；② p3/p5 拆卡方案；③ 封面预算 80/105 是否该放宽 | 加了定义就超封面预算，属规则冲突 |
| PRI-G02-S1-C02-001 | en「组数在前 vs 加数在前」的口径（上海教材 `4×3`，英文习惯 `3×4`） | 教材口径问题 |
| PRI-G02-S1-C02-005 | `numeric_tokens` 顺序敏感要不要放宽（或改中文基准语序） | 门禁设计决策；不放宽则本主题数学上无解 |
| PRI-G02-S1-C04-001 | 二年级是否出现 `∠AOB` 记号（rev8 判超纲、rev9 要求显示） | 学段内容边界 |
| PRI-G02-S1-C04-002 | ① 是否保留 `直角=90°`；② 87.6° 这个"近似直角"是否可用于二年级判断练习 | 学段内容边界；评审两轮相反 |
| PRI-G02-S1-C04-003 | 是否接受「压到 21 字符的标题」换取单行（否则必须重排 p2） | 文案/版式的取舍 |
| PRI-G02-S2-C03-002 | 是否接受把英文复合形容词写成 `5 minute`（去连字符）以过 parity，还是修 `numeric_tokens` | 门禁缺陷的绕过 vs 修正 |

另需 owner 授权的**机制层**改动（不在本次范围，但这是真正的根因）：
`scripts/workflow.py` 门禁顺序/反馈带宽（§6-1）、`scripts/bundle.py:numeric_tokens`（§6-3）、
`communication.py` 英文预算与 `.block` 容器 CSS（§6-2/4）、review prompt 的 issue 回填（§6-5）。

---

## 9. 残余限制（必须知道）

1. **数学评审没有重放**。所有"改后能否过数学评审"都是**未验证**的；我只能验证 4 道确定性门禁
   （schema / parity / communication / 浏览器审计）。`patches/` 里 4 个主题的确定性门禁全绿，
   但它们仍可能被数学评审挑出新问题（尤其 C02-001 的补页方案）。
2. **拆卡方案只做了一个完整原型**（C06-001 6→7 卡实测 PASS）。其余 8 个主题的拆卡只是**容量依据 + 动作清单**，
   没有逐一渲染验证。
3. **版式实测用的是"绕过通信门禁"的渲染路径**（`harness/render_nocomm.py` 把 `communication.review`
   临时打桩成 PASS）。它只影响"是否生成 HTML"，不影响 `.card` 的 CSS/尺寸/mode，因此块高与溢出像素可信；
   但这条路径本身不是生产线路径。
4. **浏览器版本差异**：本次实测 `159.0.8154.6`（与 checkpoint 记录一致）；早期某些 manifest 记录为 148，
   说明历史运行用过不同 Chromium，像素级结论以当前版本为准。
5. **`round`/`attempts` 语义**：`attempts` 是队列层重试次数（本批多为 1，C06-001 为 2），
   与 9 轮修复无关；不要把它当作"只试了 1 次"。
6. 本报告未评估未阻塞主题，也未评估 `notes/**` 下已存在的资产；`VISUAL_SKIPPED` 的主题不在范围内。
