> **2026-12-25 更新**：逐题 push 已移除，控制器改为持久队列 + 两 worker + 串行本地提交，
> 并新增结构化整页重写与浏览器存证。本文以下内容保留为 2026-12-22 的历史记录；
> 现行机制见 [repair-pipeline-2026-12-25.md](../repair-pipeline-2026-12-25.md)。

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

## macOS 全库后台运行

在仓库根目录执行。启动前确认 main 已同步，本机 Pi 已登录，磁盘空间充足，且同一仓库暂时没有其他改写或提交工作。历史审计的 1,071 个 ID 和 6,426 份源稿在启动时逐路径核对。以后若新增笔记，须先更新队列范围。67 个尚无成品的目录记录不进入本次修订。

```bash
tools/repair_background.sh monitor
tools/repair_background.sh start
tools/repair_background.sh status
tail -f "$HOME/.local/share/math-notes-repair/production.log"
```

- `monitor` 单独启动只读的 [本机进度页](http://127.0.0.1:8001/)，每 20 秒刷新。页面只显示进度、标题和时间。关闭浏览器不停止生产。原站 [本机图书馆](http://127.0.0.1:8000/) 服务的是最近一次完整构建，和生产队列独立。新提交需要重建才会反映在静态站点。
- `start` 使用 screen 托管 nohup 和 caffeinate，等价的控制器参数为 `run --all-existing --push`。两条固定分片各自推进，控制器单独负责逐题提交与非强制推送。单分片完成后另一条继续。遇到短暂 Pi 故障按 30、120、300 秒等待再试；鉴权、持久故障、远端分叉或工作区冲突须检查日志，不能自动覆盖。禁止同时启动旧脚本。
- `tools/repair_background.sh stop` 发出停止标记，让已经领取的任务收尾。确认生产会话结束后，`tools/repair_background.sh resume` 移除标记并从正式记录继续。重启或注销后要手动恢复。不要删除 pending.json 或强制重置 main。
- `caffeinate -is` 仅在生产会话期间阻止空闲睡眠，允许息屏，建议接电、开盖。强制睡眠、合盖实际睡眠和关机期间，本地进程不能计算。恢复后检查进度和网络。后台服务不会修改永久电源设置。
- `complete` 只统计已推送和经复核无需改动的条目。`needs_review` 单列 partial 和 blocked。剩余项 `remaining` 包括正在处理及暂停的任务。即使一次遍历已结束，也必须单独处理待复核项。历史异议随中断保留。最后仍须按仓库规范验收审核证据和发布状态。
