# Math Notes × Manim 数学视频：源码审计、分层生产和增量构建

> 2026-12-04 审阅。参照仓库：`1998x-stack/manim_math@8d5263586bcd0b72550951e2429774a687692a3c`；适配目标 `1998x-stack/math-notes`。这里说明已实现的能力与仍需独立验收的环节，不把模板/旧 MP4/CI 静态测试当作已审核成片。

## 1. 原 `manim_math` 实际流程（不是“输入题目立即生成 MP4”）

上游 `README.md`、`docs/engineering/scene-workflow.md`、`videos/README.md`、`scripts/library/{topics,registries,scaffold,publications,site}.py` 和两套 Skills 合起来才构成其工作流：

```text
Topic/教材/原题/遗留 scene 候选（稳定 ID、来源、权利）
  ↓ curriculum-prompt-suite: 范围、先修、Prompt/课程契约
math-spec / ProofSpec: claim、前提、定义域、证明、反例、测试
  ↓ 教学分镜: shot_id → claim_id → object_id → checkpoint
storyboard.md → 人工或 Agent 编写独立数学模型 + Manim Scene
  ↓ 静态 AST、py_compile、数学和几何测试、对象生命周期
预览真实渲染 → 帧/字幕/布局/动态边界审阅
  ↓ 正式 Manim 渲染 → ffprobe/音轨/素材版权检查
publication + 哈希证据 + 人工终审 → 显式纳管/网站展现
```

上游已经将 `data/topics`、`data/scenes`、`data/artifacts`、`videos/*/publication.json` 及旧画廊兼容数据分离。上游 README 报告的 675 个 Topic、582 个 Scene 候选及 1,054 个历史媒体条目只是**库存/历史记录**，不能理解为同数量的视频已通过数学、视听和发布验收。历史录像、同名 Python 文件、类名推断都不能自动继承 pass。原 `docs/architecture/phase-3-production-kernel.md` 还有明确的规划项；它不是“全自动视频工厂已上线”的证据。

### 从上游抽取的实用能力

- `curriculum-prompt-suite`：来源/课程学段、知识点 Prompt、数学断言与分镜合同、平台适配、契约检查脚本。
- `manim-video-production`：动态 Scene、几何模型/退化条件、AST 审计、运行时 checkpoint、中文字体/MathTex 规则、竖屏安全区、视频/ffprobe 及课程专项脚本。
- `scripts/library` 的实践：身份稳定、状态与文件分离、旧作品不猜测迁移、输入和证据哈希绑定、未知权利即禁止声称已发布。
- 上游暴露的风险：重合/共线和零分母、Axes 单位与坐标、Transform 对象引用、updater 曲线奇点、MathTex 中文/Unicode、字幕遮挡、旧 MP4 音轨覆盖，以及一个视频以文件名绑定知识点的错误假设。

两套 Skills **完整镜像**放到 `.pi/skills/` 与 `.claude/skills/`；保留上游脚本、几何示例和回归测试，并新增 `references/math-notes-integration.md`。不修改 `math-note-design` 或其主题/品牌配置。

## 2. 为什么视频不能塞进现有六版本 Notes 队列

当前 Notes 的真实生产单位是一个 `topic_id` 的 `zh-CN/en × xiaohongshu/douyin/wechat` 六版本，在 `scripts/cli.py`、`queue_db.py`、`workflow.py` 和 `scripts/state/bundle-v2` 中具有自己的检查点、封存和恢复事务。`scripts/core.py:skill_digest()` 会收集根 `scripts/*.py`、主 `AGENTS.md` 等产生指纹；直接改旧 runner 可能把已完成图文误标为需要重新生产，或使已封存检查点不兼容。

因此本次采用 **单一 Topic 索引，两条独立生产链**：

| 方面 | Math Notes | Manim 视频 |
|---|---|---|
| 权威数据 | `data/topics/**/*.jsonl` | 同一份 Topic，绝不复制成第二套 |
| 任务粒度 | 一个 Topic 整包六版本 | 一个 Topic + language + platform + profile |
| 产物根 | `notes/` | `videos/` |
| 运行入口 | `python -m scripts.cli` | `python -m scripts.video.cli` |
| 状态/缓存 | `scripts/state/bundle-v2` | `scripts/state/video-v1` |
| 审核 | 逐页公式/PNG/教学一致性 | 逐 claim、shot、动态帧、成片/音轨 |
| 已完成保护 | 既有六槽 seal | 新视频构建 ID + SHA + 真实媒体探测；publication 不自动修改 |

**笔记已完成**并不代表视频已完成；**视频变更**不要求重新生产笔记；平台语言字幕应有独立画面复核，不能仅替换页脚。

## 3. 文件布局、素材边界、交付路径

```text
math-notes/
  data/topics/**/*.jsonl                   # 唯一知识点索引（不变）
  notes/<stage>/<track>/<unit>/<ID>/...     # 已有六版图文（不变）
  videos/README.md
  videos/<stage>/<track>/<ID>/
    zh-CN/
      douyin/                               # 视频版默认；其他平台按需创建
        input.json                         # 权威 topic 行的来源快照与 hash
        math-spec.json                     # 定理、前提、反例、测试；初始 not_run
        storyboard.md                      # shot_id/对象生命周期/讲解节奏
        scene.py                           # 创作后才出现（绝不伪造）
        model.py                           # 可选纯数学模型
        tests/test_math.py                 # 可选独立测试
        assets/                            # 经许可/哈希登记的音乐、SVG 等
        publication.json                   # 唯一公开状态；初始 draft
        review.md                          # 真实人工/模型审核记录
        evidence/                          # 数学、关键帧、字幕、音轨、许可
        preview/                           # 采纳的预览（不由 scaffold 伪造）
        render/                            # 经审核的中间媒体
        final/                             # 显式纳管/发布的最终视频与封面
      xiaohongshu/ ...                     # 仅按需创建
      wechat/ ...
    en/ ...                                # 仅按需创建
  scripts/video/
    core.py                                # 版位、草稿、输入哈希和核验
    render.py                              # Manim 实际子进程/ffprobe/不可变收据
    cli.py                                 # video 专属 CLI
  scripts/state/video-v1/                 # 已有 .gitignore 忽略；不上传到 Git
    locks/<ID>-<language>-<platform>.lock
    cache/<ID>/<language>/<platform>/<profile>/<build-id>/
      video.mp4
      render.log
      receipt.json
    failures/<ID>/<run-id>/                # 失败诊断，不当作成功证据
  .pi/skills/manim-video-production/       # 上游自包含包 + adapter
  .claude/skills/manim-video-production/   # 完全相同镜像
  .pi/skills/curriculum-prompt-suite/
  .claude/skills/curriculum-prompt-suite/
  tests/test_video_pipeline.py
  .github/workflows/video-pipeline.yml
```

`<stage>/<track>` 使用既有 `catalog.group(row)`；例如初中七年级为 `junior/g07`，A-level 可用 `senior/a-level`。**不先批量创建空视频目录**，也不为笔记文件夹复制六套内容。`final/` 是明确验收和纳管后的正式交付位置；大文件推荐 Git LFS 或可验证的对象存储（附 SHA256/版权和持久 URL），不要在普通 Git 历史里无界加入大型 MP4。当前 CLI 只写本地渲染缓存，不擅自复制到 `final/` 或站点。

## 4. 已实现的 CLI 与明确边界

```bash
# 只读 inventory；默认至多 25 个 Topic
python -m scripts.video.cli plan --topic JUN-G07-S1-C09-001
python -m scripts.video.cli plan --limit 20

# 按需创建一个版本；重复执行仅安全跳过
python -m scripts.video.cli scaffold JUN-G07-S1-C09-001
python -m scripts.video.cli scaffold JUN-G07-S1-C09-001 --language en --platform xiaohongshu

# 完善 math-spec/storyboard/scene.py 并执行独立数学/静态检查后：
python -m scripts.video.cli render JUN-G07-S1-C09-001 --profile preview --scene-class Lesson
python -m scripts.video.cli render JUN-G07-S1-C09-001 --profile final --scene-class Lesson

# 读状态、检查哈希/收据与输入是否仍然一致
python -m scripts.video.cli status --topic JUN-G07-S1-C09-001
python -m scripts.video.cli verify --topic JUN-G07-S1-C09-001
```

`plan` / `status` / `verify` / `scaffold` 不调用模型、Manim 或网络。`render` 明确执行作者自选的本地 `scene.py`，需要可信代码和完整本地 Manim/TeX/字体/ffprobe；不能在不可信 PR 上无沙箱执行。可选择 270×480 / 15 FPS 预览与 1080×1920 / 30 FPS 正式渲染，最终仍以真实 ffprobe 为准。视频创建不自动使用源图片当动画，也不自动配乐/发布。未经证明/视觉/音频/版权审阅，publication 不得从 draft 提升 published。

### 增量构建与重用判定

**来源指纹**：该 Topic 的完整权威 JSON 行 hash 与 input 快照；作者文件（spec、storyboard、Scene、model、tests、assets 等）的每个文件 SHA；视频 Skill 全目录 SHA；选用的 Scene 类、Manim 版本、Python 版本、画幅与 FPS。所有字段组合为 `build-id`，预览/正式分别计算。修改发布状态、审核文档或新加视觉证据不会自动重新渲染视频内容。

**命中时**：旧 `receipt.json` 的 build-id、材料表、视频 SHA、渲染日志 SHA 和 ffprobe 证据必须一致，`render` 还重新运行 ffprobe；符合才返回 `reused`，不重新执行 Manim。**失效时**：任何作者输入变化都生成全新 build-id，旧输出保留；旧输出被篡改或有媒体而无收据则 **BLOCKED**，绝不覆盖。**中断时**：未完成任务保存在 `.incomplete-*` 临时目录，失败移至 `failures/`，不会伪造 pass；已完成缓存可在下次命中。**已发布时**：`render` 拒绝原位修改，须经独立修订程序重新审核后推广。

不能仅通过“有 .mp4 / git commit / pass 字段”确定有效；本地哈希与真实视频探测负责技术证据，数学/人工/授权另有独立门禁。缓存的 `receipt_status` 是静态完整性检查，**只有 `render` 重用路径实际重新探测了媒体**；纯 `verify` 不等同重新进行人工视觉或音轨验收。

## 5. 计划中的视频 Agent Loop（尚未实现）

当前落地的是 **技能+单版本草稿+真实渲染/校验+可复用缓存**，不是无人值守的自动视频生成服务。后续迭代应在 `scripts/video/` 增加独立任务队列与分阶段状态机，而不是修改原 Notes runner：

```text
PENDING → SOURCE_CHECKED → MATH_REVIEW → STORYBOARDED
       → SCENE_CANDIDATE → STATIC_CHECKED → PREVIEWED
       → FRAME_REVIEW → FINAL_RENDERED → MEDIA_REVIEW
       → READY_FOR_HUMAN → PUBLISHED（显式审批）
       ↘ BLOCKED / FAILED / INTERRUPTED（保留现场）
```

- 生产者：一个 Topic 的数学理解/分镜一次生成，双语可共享数学核，但字幕/旁白/平台画幅要各自校对；两个 Agent 并发只是调度上限，不能让同版本两个 Worker 同时改文件。
- Review/Fix：独立数学检查和可测断言；失败只修复对应 shot/claim，有限轮数，输出诊断结构和单独 commit；没有真实渲染不能宣称视觉 pass。
- 队列：SQLite 中采用 `(topic_id, language, platform, profile, input_hash)` 作为稳定任务身份；锁与租约、心跳、SIGTERM checkpoint、原子升级、多阶段事务日志；`done` 必须由媒体/审核 seal 证据支持。
- 发布：人工核验 rights、音轨、逐帧和教学效果后记录 `publication.json`、版本化 `final`、持久下载 URL 和 site 派生索引；先做影子对比与平台遮挡浏览器检查，不影响既有 Pages 与历史 Manim URL。

## 6. 分层门禁与现实局限

| 门禁 | 可自动完成的部分 | 不能由脚本推定的部分 |
|---|---|---|
| G0 输入/复用 | Topic ID、来源 hash、既有版本检查、只增不覆盖 | 原教材课时映射不明时不能凭猜测补齐 |
| G1 数学 | 范围/定义域/反例/符号/数值断言、几何退化测试 | 普遍命题的严格证明与教学适切性 |
| G2 Scene | AST、独立模型测试、MathTex 模式检查 | 只有实际 TeX/Manim 才能复现字体/API 问题 |
| G3 预览 | 实际渲染、命令/输出日志、ffprobe | 动态标签遮挡、几何错位、整段字幕时序 |
| G4 正式媒体 | 分辨率、帧率、时长、原音轨存在性、哈希 | 旁白清晰、背景音乐授权、平台遮挡 |
| G5 发布 | 明确作品 ID、manifest、证据、URL | 用户显式授权与人审 |

本次变更**未实际生产新的教学视频**，未运行真实 Manim/TeX 渲染，也未操作 `main`、原已发表 Notes、旧视频、网站或发布状态。CI 静态与单元测试只能证明模块行为；不替代真实 Manim/浏览器/人审。既有 `scripts.cli` 的 fingerprint 输入保持不变，避免扰动已封存的笔记生产事务。

## 2026-12-05 可信构建深度审查（补充）

参见两套 Manim Skill 的 `references/manim-ce-production-contract.md`（官方 CE 0.22.1、配置、运行时、渲染和 FFmpeg 来源）。v2 构建身份包含环境、runner 和 edition；实际渲染复制作者文件并固定临时配置和 seed，检查完成后原始和副本材料仍相符。媒体通过需真实完整解码，已有收据还核验动态 checkpoint 文件。孤立、损坏或未封存缓存不能视为新任务。real-manim CI 使用可信 fixture 实际渲染两个画幅，区别于 mock 测试和课程数学/视觉审核。未封存的 SIGKILL 现场需要明确恢复，外部文件、原生库和未声明字体/插件依赖仍需固定容器与更严格依赖闭包。
