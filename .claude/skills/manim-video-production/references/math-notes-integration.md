# Math Notes adapter: reusable evidence-based video production

## Facts, identity, and routing
- Source of truth: `data/topics/**/*.jsonl` and `tools/catalog.py`; identity is `topic_id` rather than a Scene filename/title.
- Video edition: `videos/<stage>/<track>/<topic_id>/<language>/<platform>/`, matching `catalog.group`. Default is `zh-CN/douyin` for video. Existing Math Notes default remains `zh-CN/xiaohongshu`.
- The note folder and six editions are separate products, never an implicit requirement to generate video, nor a reason to reopen a completed note.
- Check `python -m scripts.video.cli plan --topic ID` before generation; `scaffold` only on a missing edition and refuses overwrite.
- Render through `python -m scripts.video.cli render ID --scene-class ActualScene --profile preview` or `--profile final`. No default auto-publish.
- `python -m scripts.video.cli verify --topic ID` compares immutable media receipts, hashes, and current source; if changed, issue a new build rather than altering completed output.

## Contracts
- `input.json`: immutable snapshot of canonical Topic ID, title and source hash for this edition; do not manually change the authoritative Topic.
- `math-spec.json`: explicit claims, assumptions, domain, evidence, edge cases and counterexamples. A blank template means not reviewed.
- `storyboard.md`: shot_id, learning fact and claim IDs, object lifecycle (create/update/replace/remove), subtitles, durations, transitions and review frames.
- `scene.py` and explicit Manim class: mathematical model in independently testable pure functions; Scene only animates verified data. Existing manim_math scenes may be referenced after provenance and license checks, not copied by title matching.
- `publication.json`: review status; artifact production and successful ffprobe do not mean the lesson is mathematically or visually approved. Rights unknown remains unapproved.
- `scripts/state/video-v1/`: disposable/reusable local render cache, receipts, locks and failure reports. Never reuse a cache whose SHA or input fingerprint differs.

## Gates and states
- Curriculum/source → math assertions/proof/domain → storyboard learning flow → code/AST/unit tests → real preview frames → final video + ffprobe → actual human math/visual/audio/rights review → explicit publication.
- Report `pass/fail/not_run/blocked` separately. Syntax pass is not a render pass, ffprobe pass is not visual pass, visual pass is not proof, old MP4 presence is not approval.
- Review at 9:16 phone scale, safe areas for platform overlays, Chinese Text with fonts actually installed, MathTex formula, animate dynamic values and lifecycle in measured keyframes. English must be localized and re-audited.
- Avoid unauthorized music; don't overwrite voice track. Do not automatically post to Douyin/Xiaohongshu/WeChat.
- This video package is under `scripts/video/` so changes do not mutate the current `scripts/cli.py` note runner fingerprint or SQLite state.

See `docs/video-production-architecture.md` and `scripts/video/README.md` at repository root.
