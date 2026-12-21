---
name: math-note-repair
description: 逐个知识点审查和修复 math-notes 的既有中英文阅读稿、源稿、配图与导出差异。支持两个 pi CLI 工作进程按 topic 分工。仅用于有修订授权的既有笔记。
---

# 逐篇修订数学笔记

## 受控 CLI 模式

若收到 tools/pi_repair.py 发来的 JSON 数据，仅完成对应的无工具编辑或复核阶段。控制器提供数据，按末尾接口约定返回 JSON。不得尝试终端、网络、读凭据或直接提交。控制器按 ID 分配两个独立临时目录，集中验证、串行提交和推送。下面的直接操作步骤由控制器或人工交互模式执行。

| 可复现的脚本检查 | 需要语义判断的工作 |
| --- | --- |
| 核对六版路径、问题反馈顺序、空段、下标、正文差异、图注边界 | 重做例题和练习，检查条件是否充分、解是否唯一，避免题与答案偷偷换了数 |
| 检查同语字段及 MathML 结构、图片哈希、清单和 ZIP | 判断等价变形、反例、单位、图文是否相符，中文和英文是否同义 |
| 逐页量标题行数、正文最小字号、图内字和区块溢出 | 判断留白是否合理、插图是否必要、练习是否提前泄题、难度是否适合该年级 |

阅读稿中已有的辅助图保留在 figures 下。同步回 Skill 输出时，逐张登记 illustrations.json，图集单独展示。卡片本身必须独立可读。辅助图的几何和光学质量仍待目检。参考 docs/gotchas.md 的 G-072 至 G-081。

## 领取任务

一次调用只接受一个明确的 topic ID。读取根目录 AGENTS.md、README.md、两份 schemas、对应 JSONL 行、P0 纠错证据与 .pi/skills/math-note-design/SKILL.md。用 catalog.note_dir 定位，识别原题、学段、先修条件、语言、平台和受众。不要将小学六年级与初中六年级合并。

两个进程从同一快照的 worker 0、1 队列分别按顺序取一行。每个进程用独立 worktree、分支、临时目录和浏览器输出。一个 ID 的所有版本归同一个进程。拒绝跨 ID 写入。检查工作树中已有改动，保留他人的修改。单篇结束即退出，控制器按已验证的提交或明确阻塞记录推进游标。禁止两个进程共同写队列、_site、主分支或 Skill 镜像。

## 复现与定位

在仓库根目录运行，ID 由调用方传入。队列的 @ 后面是从 1 开始的卡号。先查看实际错误及所有六份阅读稿。

```bash
work=$(mktemp -d)
python tools/note_audit.py --topic "$ID" --out "$work/before.jsonl"
```

- `layout` 优先处理越界、重叠、正文或图注挤进结论。核查图形子元素和实际标签，不能只看容器。
- `source_diff` 表示现有 HTML 和 Skill 重建结果不同。先分别读取 content.json、note.html、figures、原版 PNG、review.md。提取阅读稿独有的例子、条件、图注、纠错和方法，再决定保留什么。禁止用旧 JSON 直接覆盖改良稿。
- `platform_text` 是与同语小红书正文标记的差异。逐卡对照三平台，辨别排版、措辞和数学分歧。`mathml_pair` 比较同平台双语符号，仍需核对译文。
- `fragmented_lead` 检查绝对值、行列式、条件概率的竖线。不得按竖线拆句。用 a=−5 检验 √(a²)=|a|，用 x=−2 检验 |x−2|≤3 的边界与反例。检查有无裸露下标、空段和残缺标点。
- `text_only_cover`、`plain_scripts`、`warnings` 属于检查线索。避免机械加图、替换变量、删条件或统一缩小字号。

## 独立求解与编辑

重算原题、例题、练习和反馈，写出至少一个边界、反例或代回检查。核对图示比例、单位、坐标、正负号、定义域和等号条件。概率写清分母与独立性。字幕、标题、正文、MathML、图示和答案必须一致。用具体问题引入，每页解释一个关键推理，例题后给独立练习，下一页反馈并解释常见错误。优先删重复提示、缩短英文长句、按词义断行。保留数学条件，必要时拆页。

## 同步与交付

按 math-note-design 规范修改有授权的现有 content.json。用原生 MathML 和受支持的精确图形。先在临时目录重建，无法表达原图时保留原文件并记录阻塞，禁止用无关图替代。对每个修订版本运行以下命令，每个版本使用独立的空输出目录。

```bash
skill=.pi/skills/math-note-design/scripts
python "$skill/communication.py" "$dir/content.json"
python "$skill/build.py" "$dir/content.json" --out "$out/note.html"
python "$skill/export.py" "$out/note.html" --out "$out/png"
```

核对 180、360 和 1080 像素视图。逐卡检查图注、文字交叠、答案泄露、页码和 profiles.json 中的真实账号。六版齐全时运行 `python "$skill/check_variants.py" "$topic"/*/*/content.json`。仅在核对无遗漏后一起更新对应 HTML、PNG 和 manifest，清理本篇已替换且无引用的旧配图。写 review.md，列出计算、具体修改、复测和残留。未做的审查写 NOT_RUN，不提升出版状态。

再次运行单篇审计并对比页码，执行仓库规定的 catalog、建站和测试。只提交该 ID 的明确修复，报告路径、验证结果及阻塞。仓库级报告和 PR 由控制器统一处理，不自动合并或发布。
