# 逐篇修订控制器

自 2026-12-22 起在 main 上开发。历史分支 repair/pi-20261221 已并入 main，不要在旧工作树运行旧版启动脚本。主线使用固定 [队列快照](queue.jsonl)，和新稿生产 SQLite 队列分开。先在仓库根目录配置 Python 3.12、Playwright Chromium、Pillow、jsonschema、SymPy 及已登录的 Pi CLI。

## 限定样本试跑

```bash
S="$HOME/.local/share/math-notes-repair"
P="$S/venv/bin/python"
"$P" tools/pi_repair.py status
"$P" tools/pi_repair.py pilot --attempts 1 --topics ALE-S1-C03-03 ALE-S2-C01-01
```

试跑只取明确列出的 ID。每个 ID 全部六版归一个固定分片。同一分片内顺序处理，两个分片可以并发。只有一个分片有任务时只运行一个 Pi。每题最多尝试 1 至 3 次，默认 3 次。每次编辑和复核分别启动无工具、无会话的 Pi，均使用 iagent/standard 和 high，不覆盖上下文上限。两次判断来自同一模型，不代表人工复核。

输出目录为启动时打印的 `$S/pilot-*/`。其中 run.json 记录版本和范围，progress 记录每题状态，summary.json 汇总结果。每次尝试单独保存 before.json 和可用的提案、候选稿或错误。失败时清理临时图片。试跑不会更新正式进度、覆盖正文、提交或推送。即使进程正常退出，也要核对每题状态。

## 如何判断结果

1. 查看 before.json。reading 表示浏览器实测的现有阅读稿错误，source 表示从原始 JSON 重建后的错误，drift 表示 HTML 和重建稿不同。只有 reading 越界时，首先核对阅读稿特有的图文和图注。
2. 对照 proposal.json、candidate.json 和实际正文。只允许修改原有文字字段，允许单语修改。任何被过滤的字段都要查明原因。两种语言的公式、数值、运算符、单位和题意必须复核。原图进入辅助图集时，模型只获得文字说明，几何与清晰度仍待目检。
3. ready 表示候选通过独立会话复核、Skill 构建、DOM、六版导出、清单、ZIP 和重建检查。partial 表示部分字段被撤回或曾有独立复核异议，即使导出通过也不自动提交。unchanged 要求无未解的阅读稿或源稿差异并经复核。blocked 需要人工处理，paused 优先排查运行环境。所有候选都保持 reviewing，未做人工视觉验收记为 NOT_RUN。

## 正式队列

仅在已授权按队列顺序修改并推送 main 时，使用 `"$P" tools/pi_repair.py run --rounds 1 --push`。每轮每个分片最多一题，范围与 pilot 相互独立。必须在干净且已与 origin/main 同步的 main 启动。模型不能写 Git。控制器按题串行提交，非强制推送，核对远端提交。源稿或候选的文件指纹变化时拒绝续交。

- `touch "$S/STOP"` 让控制器在当前任务或轮次后停止。恢复前确认停机原因，再移除自己的 STOP。pilot 和 run 共用文件锁。
- 正式状态位于 `$S/progress/<ID>.json`。pushed、blocked、partial、unchanged 跳过。修复阻塞后先归档对应记录，再明确安排复测。旧版 ready 缺少指纹，需重新验证。
- pending.json 表示提交或推送尚未确认。工作树干净时控制器核对基线和提交范围。工作树脏时检查 git status、差异和候选目录，不得自动覆盖或清理。不要同时启动旧版控制器。
- 完成后运行 catalog、完整建站、单元测试及浏览器烟测，另行复核数学和视觉。不得凭自动结果提升出版状态。
