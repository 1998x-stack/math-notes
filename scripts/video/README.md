# Video pipeline（独立于图文 Pi Agent Loop）

此包仅通过 `python -m scripts.video.cli` 调用，**不修改 `scripts.cli`、`scripts/queue_db.py` 或图文六槽状态**。共享 `tools/catalog.py` 的 Topic ID 与目录分类；默认视频语言/平台是中文/抖音，图文的中文/小红书默认不变。

```bash
python -m scripts.video.cli plan --topic JUN-G07-S1-C09-001
python -m scripts.video.cli scaffold JUN-G07-S1-C09-001
# 按 Skills 编写 math-spec.json、storyboard.md、scene.py 和独立数学测试
python -m scripts.video.cli render JUN-G07-S1-C09-001 --profile preview --scene-class Lesson
python -m scripts.video.cli render JUN-G07-S1-C09-001 --profile final --scene-class Lesson
python -m scripts.video.cli verify --topic JUN-G07-S1-C09-001
```

运行环境：Python 3.11+；预览/正式渲染额外要求 Manim Community、FFmpeg/ffprobe、适当字体与 TeX。plan/scaffold/status/verify 不需要 Manim。CLI 不直接调用 Pi 或自动创作证明；生成和审查内容依照 Skills 逐门禁实施。真实渲染才产生 MP4；缓存的媒体门禁通过**不**代表数学、视觉、音轨和授权通过。

状态与幂等性：

- `scaffold` 对已完整且来源未变的版本只返回 reused，不重写任何文件；残缺或来源改变的版本 BLOCKED，需版本化修订。
- `render` 使用作者输入、Manim Skill 全部内容、画幅/FPS、Manim 版本、Python 版本、显式 Scene 类名组成内容指纹；相同构建先验 SHA 与媒体收据，通过则 SKIP。新输入生成新的构建 ID。
- 缓存位于 `scripts/state/video-v1/cache/<topic>/<language>/<platform>/<profile>/<build-id>/`，包含 `video.mp4`、`receipt.json`、`render.log`。缓存可以本地保留/备份，不作为 Git 源文件提交。
- 已存在输出而缺收据、缓存 SHA 与收据不符、输入不同或正式发布中均不得覆盖。失败构建仅留下本地失败证据，已成功构建仍可直接复用。
- 发布工件由人工审核后**显式**复制或登记至 `videos/.../final/`；发布所需 proof、视觉、音频、权利以及对外 URL 均不由渲染命令伪造。

见 `docs/video-production-architecture.md` 与两套镜像 Skills 下的 `manim-video-production` / `curriculum-prompt-suite`。

## 2026-12-05 渲染可信度增强

- 固定 Cairo/MP4/随机种子和逻辑 9:16；渲染使用独立源快照、临时 HOME/XDG 与显式 config，禁止把该隔离当安全沙箱。
- 构建身份升级到 v2：加入运行器 SHA、工具二进制与版本、Python 包版本清单和字体清单；旧收据不会被当作 v2 命中。此机制不能覆盖任意外部导入、系统库或未声明资产，生产需固定镜像。
- Manim 真实运行后检查实际 ffprobe、完整 FFmpeg 解码、Skill AST 与 checkpoint 证据；失败保留日志，缓存复用重新探测媒体。未生成 checkpoint 为 not_run，不是视觉通过。
- CI 中 `real-manim` 使用锁定的 Manim CE 0.22.1，独立 fixture 验证中文、TeX、updater、ReplacementTransform、关键帧、预览/正式画幅和重复执行。它并非实际课程审核。

### 中断恢复与发布边界

`python -m scripts.video.cli recover ID` 在独占版本锁下处理遗留 `.incomplete-*`：未封存的日志和资产归档，完整收据经哈希校验后重新提升，不重复渲染；有冲突时保留现场并返回 blocked。SIGTERM 走中断路径，Manim 子进程持有版本锁并在正常超时/中断时终止进程组。SIGKILL/系统断电后的外部孤儿进程仍应由操作者确认，不把目录隔离称为沙箱。publication 仅校验、不会自动发布；手工写 published 而没有完整成片、权利与绑定证据的状态会被拒绝。`status` 中 reusable 是静态材料/收据匹配候选，只有 `render` 会再验证实时运行环境并实际跳过。独立 Skill 的 `production_check.py --render --preview` 现在只进行低清预览，不自动生成正式成片；每个渲染均有完整解码检查。
