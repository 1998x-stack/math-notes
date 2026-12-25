---
name: math-note-repair
description: 逐篇修订 math-notes 既有中英文阅读稿、源稿、配图与六版导出。控制器只做本地提交，两个并行编辑进程按 topic 分工，不推送远端。仅用于有修订授权的既有笔记。
---

# 逐篇修订数学笔记

## 受控 CLI 模式

控制器（`tools/pi_repair.py`）用 `--no-session --no-tools --skill math-note-repair` 调用本 Skill。
模型只产出结构化判断，读写仓库、验证、构建、导出、提交全部由控制器完成。禁止尝试终端、网络、读取凭据或提交。

| 可复现的脚本检查 | 需要语义判断的工作 |
| --- | --- |
| 六版路径、字段白名单与字符上限、双语数字与运算符序列 | 重做例题和练习，检查条件是否充分、解是否唯一 |
| `communication.py`、`build.py`、Chromium 实测（越界、重叠、截断、小字、对比度） | 判断等价变形、反例、单位、图文是否相符、中英文是否同义 |
| PNG/清单/ZIP 逐字节、重建一致性、提交只含本题路径 | 练习是否提前泄题、讲解是否真的解释了关键推理、难度是否适合该年级 |

参考：`references/math-correctness.md`、`references/pedagogy.md`、`references/editorial-design.md`、
`references/anti-ai-slop.md`、`references/diagrams.md`、`references/bilingual.md`、
`references/visual-acceptance.md`。机器检查通过不等于视觉验收；无视觉模型时记 NOT_RUN。

## 领取任务

一次只处理一个 topic。控制器用队列租约原子领取，两个 worker 并行、各自隔离临时目录，
Git 提交由唯一协调者串行执行。读取根目录 AGENTS.md、两份 schemas、对应 JSONL 行、P0 纠错证据与
`.pi/skills/math-note-design/SKILL.md`；定位用 `catalog.note_dir`。不合并不同学段的同名年级。

## 复现与定位

```bash
work=$(mktemp -d)
python tools/note_audit.py --topic "$ID" --out "$work/before.jsonl"
```

- `layout`：越界、重叠、正文或图注挤进结论。先看图注与图形子元素。
- `source_diff`：阅读稿与源稿重建不同。先读 `content.json`、`note.html`、`figures`、PNG、`review.md`，
  提炼阅读稿独有的例子、条件、纠错与方法，禁止用旧 JSON 覆盖改良稿。
- `platform_text`、`mathml_pair`：逐卡对照三平台与双语符号，仍需核对译文。
- `fragmented_lead`：绝对值、行列式、条件概率的竖线不得拆句。
- `visual`（本次新增）：卡片截断、MathML 未渲染、区块重叠、图形子元素越界；`contrast` 为警告线索。
- 其余（`warnings`、`text_only_cover`、`plain_scripts`）是线索，不是必须动手的指令。

## 独立求解与编辑

先独立重算原题、例题、练习与反馈，写出边界、反例或代回检查。核对图示比例、单位、坐标、符号、
定义域与等号条件。概率写清分母与独立性。字幕、标题、正文、MathML、图示与答案必须一致。

只做能证明收益的最小改动，两条通道：

1. `changes`：卡片/区块文字字段（`title,lead,eyebrow,takeaway,cue,caption,blocks[].title,blocks[].text`）。
2. `pages`：整页结构化重写，用于文字改不动的缺陷——版式 `layout`、图形 `figure/figure_spec/figure_scene`、
   公式 MathML、区块数量与顺序、删除阅读稿独有的预答。中英文对应页必须结构一致、数字与运算符序列一致。

删除空洞激励、重复提示、无意义 eyebrow 与模板化总结；保留数学条件与必要的教学线索。

## 同步与交付

```bash
skill=.pi/skills/math-note-design/scripts
python "$skill/communication.py" "$dir/content.json"
python "$skill/build.py" "$dir/content.json" --out "$out/note.html"
python "$skill/export.py" "$out/note.html" --out "$out/png"
python "$skill/check_variants.py" "$topic"/*/*/content.json
```

控制器负责：六版重建与导出、DOM/PNG/清单/ZIP 校验、前后截图存证（`~/.local/share/math-notes-repair/evidence`）、
逐题本地提交（`notes(<ID>): ...`，绝不 push）、`progress/*.json` 与 `queue.db` 台账。
人工终审仍必要：`review.md` 写清计算、具体修改、复测与残留，未做的审查写 NOT_RUN，不提升出版状态。
