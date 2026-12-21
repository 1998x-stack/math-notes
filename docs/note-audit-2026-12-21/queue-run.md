# 逐篇修订队列

批次使用固定 [queue.jsonl](queue.jsonl)，与原有新稿生产 SQLite 队列分开。专用分支为 `repair/pi-20261221`。不向 main 直接提交。

## 启动和暂停

本机状态目录在仓库外。需要已有 pi 登录、Python 3.12 环境、Playwright Chromium、Pillow、jsonschema 与 SymPy。首次从包含控制器的分支创建独立 worktree。已存在则复用，不能再次执行 worktree add。

```bash
S="$HOME/.local/share/math-notes-repair"
git worktree add -b repair/pi-20261221 "$S/checkout" HEAD
cd "$S/checkout"
"$S/venv/bin/python" tools/pi_repair.py status
"$S/venv/bin/python" tools/pi_repair.py run --rounds 1
```

去掉 `--rounds 1` 持续处理到队列耗尽或停止。控制器持有文件锁。两个 pi 进程仅获数据和 Skill 文本，无 shell、MCP、编辑及推送权限。每篇用独立临时目录。两个分片分别取一篇，各自依次执行编辑和独立复核。任一时点最多两次模型调用。每题最多三次尝试，另一次审稿使用独立会话但相同模型。模型、网络、磁盘或推送故障会暂停运行。进程结束后可用原命令继续。

- `touch "$S/STOP"` 让控制器在本轮结束后停下。移除 STOP 后重新运行可继续。
- `progress/<ID>.json` 保存 editing、checking、exporting、ready、pushed、paused 或 blocked。blocked 单独复核原因，解决后将对应状态文件移出 progress 再运行。
- `pending.json` 表示提交或推送尚未确认。若工作树干净，重启将检查 HEAD 与提交主题并补推。若工作树脏，先比对日志中的临时稿、git status 与差异，不得自动覆盖现场。
- 本机若由 screen 托管，查看 `screen -ls` 及 `$S/run.log`。终端关闭不等于停机。关机或重启后需重新启动控制器。

## 交付门槛

脚本只接受已有文案字段，禁止模型直接改公式、题型、路径、图形参数或审核状态。中英文分别编辑，同语三平台复用。对照原题复核，两次模型判断均不代替人工。若结构或图形需重做，记录阻塞。现有插图单独保留在图集辅助图解中，使用原始字节与哈希。新卡片应能独立阅读。

控制器调用原 Skill 的 communication、build、check_variants、DOM 审计及 export.py。每篇对六版执行真实渲染、清单、ZIP 与源稿重建核验，经过验证才更新工作树。每篇一个 commit，串行非强制 push 后对比远端 HEAD，确认后推进。原审核状态保持 reviewing。未逐页人工验收的视觉项写 NOT_RUN。合并前统一执行 catalog、完整建站、测试及浏览器烟测，复查 blocked 和发布状态。
