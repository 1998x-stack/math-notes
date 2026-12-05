# Videos · Math Notes 数学视频工作区

**权威 Topic ID 来自 `data/topics/**/*.jsonl`，不要创建第二套课程数据。**

每个知识点按 `videos/<stage>/<track>/<topic_id>/<language>/<platform>/` 建立作品。默认视频为 `zh-CN/douyin`；与图文 `notes/` 默认中文/小红书互相独立。只有实际指定的新视频版本才创建文件夹，不批量填充无效空目录，也不凭历史 MP4 文件名领养成果。

- `input.json`：知识点来源快照；`math-spec.json`：条件/命题/证明/反例/测试；`storyboard.md`：逐镜 claim/对象/时间线；`scene.py`：经审查后由作者创建的真正 Manim 场景。
- `publication.json`：唯一公开状态（初始 draft）；`review.md` 和 `evidence/`：真实审核证据。初始 `not_run` 不可自动写成通过。
- `preview/`、`render/`、`final/`：明确采纳后的视频与辅助产物目录。可复用的实际 Manim 构建缓存在本地 `scripts/state/video-v1/cache/`，默认不会写进 Git 或自动发布。
- 平台版权/字幕/旁白/封面/许可要分别审核。正式成片的大媒体文件需要 Git LFS/对象存储策略和 SHA256，不把所有 MP4 当作小型源代码文件直接提交。
- 已完成相同输入构建返回 reused，不重复生成；坏缓存、未知资产与已发布版本禁止覆盖。来源变化应明确走新版本与审查。

操作：`python -m scripts.video.cli --help`、`python -m scripts.video.cli plan --topic ID`、`scaffold ID`、`render ID --scene-class ActualScene --profile preview`、`verify --topic ID`。

完整架构、上游分析、门禁与后续 Pi Agent Loop 规划见 [视频生产架构](../docs/video-production-architecture.md)。两套 Skills 位于 `.pi/skills/{curriculum-prompt-suite,manim-video-production}` 与 `.claude/skills` 的同名目录。
