# 数学笔记阅读稿审计与修订

基线为 main 的 `0ff28c043f`，含 #61–#134。按知识点分组，6,426 个版本覆盖 1,071 个知识点。其余 67 个目录知识点没有成品，不进入修订队列。另有 67 个已生产的知识点触发布局错误，两组互不相交。

## 抽样与复测

从每个学段和课程分组的中文小红书版本中，按路径排序后用 Python 随机种子 20261221 无放回抽取三篇。13 个年级组及 9 个其他课程组共 66 篇。小学与初中六年级分开。见 [抽样表](sample.tsv)。Skill 原有浏览器检查漏掉了部分容器内的图注挤压，例如 SUP-CRS-011 第 1 页。加查插图、图注和区块网格的子元素后，样本中有 17 篇报警，复测剩 SUP-PRI-081 第 4 页。

在 macOS 上用 Chromium 159.0.8154.6，以 1080 × 1440 卡片、1150 × 1500 视口运行 Skill 的 AUDIT_JS 和补充边界检查。正文、主标题的 360 和 180 像素可读性来自等比计算。按卡片去重，多项错误只计一次。

| 范围 | 修订前触发错误 | 复测仍触发 |
| --- | ---: | ---: |
| 6,426 个版本 | 2,183 | 180 |
| 42,816 张卡片 | 3,705 | 241 |

[布局对照](layout.tsv) 逐页列出基线错误，末栏横线表示该页复测未再命中。3,464 张消除错误，未新增报错页。剩余 180 个版本含 158 个英文、22 个中文，其中 54 个来自未变动的 Skill 原版。优先改写过长英文、拆分推导、复核图形实际边界。跨浏览器字体和换行可能变化。另有 3,543 个版本存在间距或 SVG 标签警告，需结合实际画面判读。

## 做了哪些修订

- 将 3,720 张手工插图从 png 移到同版本的 figures。建站按本地引用检查文件集合、格式、解码和符号链接，逐图复制。卡片 PNG 沿用原清单的页序、尺寸和哈希门禁。核对站点中全部 6,426 份正文、插图字节与 ZIP 文件名。
- 按卡片尝试居中、保留原比例、调整间距、行距及标题与正文层级。新出现小字警告的 19 个版本放大了图内标注，复测该批新增小字警告消失。核心改动用浏览器检查，另抽看 180 像素缩略图及 360 像素卡片，在 390 和 1440 像素宽的阅读器抽查六个版本。未逐张人工目检。
- SUP-JUN-011 与 SUP-JUN-012 的第 2 页曾把绝对值竖线拆成段落。由 −3≤x−2≤3 得 −1≤x≤5，x=−2 排除。取 a=−5，√(a²)=5。恢复两种语言的竖线，缩短重复讲解。
- PRI-G06-S1-C01-003 原答案标题重复 30 和 45。30=2×3×5，45=3²×5，故最大公因数为 15，最小公倍数为 90。JUN-G06-S2-C06-003 强调分数系数与每一项同乘公分母。SUP-CRS-011 区分 25%−20%=5 个百分点与 5/20=25% 的相对增幅，中文标题按词义换行。

全部 3,702 份修订阅读稿与原版 content.json 重建结果存在差异。网页已标出 PNG 和 ZIP 为原版。未替换原版导出、改动审核证据或标记出版。重新构建前必须保留阅读稿独有内容。源稿的既有语义审计未命中其有限规则，数学正确性和视觉质量仍需独立复核。

## 复跑

使用 Python 3.12，安装 scripts/requirements.txt、.pi/skills/math-note-design 下的 requirements.txt 和 requirements-symbolic.txt，再执行 `python -m playwright install chromium`。在仓库根目录运行。

```bash
python tools/note_audit.py --sample 20261221 --out /tmp/sample.jsonl
python tools/note_audit.py --out /tmp/all.jsonl
python tools/note_queue.py /tmp/all.jsonl > /tmp/queue.jsonl
python tools/note_audit.py --topic SUP-JUN-011 --out /tmp/one.jsonl
```

默认只读。全库可分别加 `--shard 0`、`--shard 1` 并将两个输出同时传给 note_queue.py。队列生成会核对路径覆盖和 HTML 哈希。仅在独立修订分支且有授权时加 `--apply` 处理 reviewing 阅读稿的插图和版式。此开关不执行上述五篇的人工文案修改。全库重跑不会自动更新本次历史报告。

## 两个 pi CLI 进程

[队列](queue.jsonl) 按 ID 的 SHA-256 奇偶固定分工，同一 ID 的六版归同一人。0 号 511 篇，1 号 560 篇。priority 0 优先处理布局等硬错误，1 检查符号与平台差异，2 复查剩余篇目。issues 内的 `xhs-en@2,4` 指英文小红书第 2、4 页。platform_text 比较正文标记，616 个知识点的同语平台存在差异，具体差异可能属于排版或文案。text_only_cover 和 plain_scripts 仅提示检查，不应机械添图或改公式。

在两个独立的 worktree 中分别设置 WORKER=0 和 WORKER=1。固定队列快照，每次从本进程的未完成行取一个 ID。下面一次仅调用一篇，INDEX 从 1 开始。控制器应记录已通过和阻塞结果，不能只按进程退出码判定完成。

```bash
queue=docs/note-audit-2026-12-21/queue.jsonl
ID=$(python - "$queue" "$WORKER" "$INDEX" <<'PY'
import json, sys
path, worker, index = sys.argv[1:]
rows = [x["topic"] for x in map(json.loads, open(path)) if x["worker"] == int(worker)]
assert 1 <= int(index) <= len(rows)
print(rows[int(index)-1])
PY
) && pi --no-session -p "使用 math-note-repair，仅修订 $ID 的既有六版，先读取队列线索并重现问题。"
```

本次没有启动 pi 模型批处理。详见 [逐篇修订 Skill](../../.pi/skills/math-note-repair/SKILL.md)。

## 实际执行队列

以上快照保留审计时点的数据。后续使用 `tools/pi_repair.py` 驱动，替代上面的交互示例。启动后不要再用同一清单开启第二套控制器。完整操作命令见 [运行说明](queue-run.md)。
