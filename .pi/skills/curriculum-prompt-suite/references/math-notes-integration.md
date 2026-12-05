# Math Notes Topic → Manim 视频适配

该技能继承 `manim_math` 的课程级 Prompt Contract，不替换 `.pi/skills/math-note-design`。

1. 用 `python -m scripts.video.cli plan --topic TOPIC_ID` 检查该知识点和语言/平台是否已有视频；图文六版本已完成≠视频已完成。
2. 用 `python -m scripts.video.cli scaffold TOPIC_ID` 只创建尚不存在的视频草案。该操作不生成数学证明、Scene、MP4，也不更改 notes。
3. 用 `input.json` 中的 Topic 来源快照、真实课本/试题和先修关系形成 `math-spec.json` 的 claim/assumptions/domain/justification/edge_case/test。
4. 用 `storyboard.md` 把 claim → shot_id → object_id → checkpoint 联系起来；不允许用全课图文内容直接一键朗读替代动态证明。
5. `manim-video-production` Skill 负责 Scene、视频渲染和验证；`scripts.video.cli render` 管理只追加的本地构建缓存、ffprobe、版本输入和产物指纹。
6. 针对六个 note 版本和视频版本的区别：视频任务粒度是 `topic_id+language+platform+profile`，只制作被选中的版本；不能因某个平台视频更新，重建同知识点的六版图文。
7. 技能工具返回的检查项若未真实执行应标成 `not_run`；数学审核、音视频审阅、发布均需独立证据。禁止自动标记为 published。

文档：[视频生产架构](../../../../../docs/video-production-architecture.md)（从本适配文件所在位置看，项目根路径会因技能安装方式改变；命令以仓库根目录执行为准）。
