# Manim CE 0.22.1 research and cross-stage failure contracts

Reviewed 2026-12-05. Version-specific guidance uses the official Community Edition
documentation; check the actual installed version rather than assuming every API
is compatible with ManimGL or historical CE versions.

## Required reading and implementation consequences

- Configuration: https://docs.manim.community/en/stable/guides/configuration.html
  and https://docs.manim.community/en/stable/reference/manim._config.utils.ManimConfig.html
  Programmatic config changes can override CLI. Pin renderer, format, seed,
  resolution and FPS, isolate the author directory/config/home and verify actual
  output. Do not set global pixel size, renderer, media output path or format
  from lesson code; express the logical 9:16 canvas independently of pixel size.
- Scene and lifecycle: https://docs.manim.community/en/stable/reference/manim.scene.scene.Scene.html
  and https://docs.manim.community/en/stable/tutorials/quickstart.html
  After ReplacementTransform bind the active target; after Transform retain the
  original identity. Cairo may not detect a Scene-only updater as a moving
  Mobject. Attach updates to relevant Mobjects, then remove them when finished.
- Dynamic diagrams: https://docs.manim.community/en/stable/reference/manim.animation.updaters.mobject_update_utils.html
  always_redraw rebuilds a Mobject per frame; avoid recreating MathTex each frame.
  Use stable objects, ValueTracker, DecimalNumber, and explicit sample
  checkpoints at start, midpoint, extremum, branch changes and end.
- Text: https://docs.manim.community/en/stable/guides/using_text.html
  CJK Text uses Pango; math is TeX. Verify installed font selection, missing
  glyphs and actual typeset bounds. Use explicit semantic TeX substrings for
  transformations rather than brittle submobject indices. Never replace a
  mathematical equality with a visually pleasing but invalid token morph.
- Rendering internals and tests: https://docs.manim.community/en/stable/guides/deep_dive.html
  and https://docs.manim.community/en/stable/contributing/testing.html
  Separate mathematical assertions, actual objects and graphical/video
  tests. Disable Manim's partial movie cache when validating a new outer
  content-addressed build. Pixel exactness across hosts is not guaranteed.
- Media: https://ffmpeg.org/ffprobe.html and https://ffmpeg.org/ffmpeg.html
  Container probing is not full decode; decode video and audio streams with
  ffmpeg -xerror, verify dimensions, FPS, duration, and record audio presence.
  Neither proves narrative timing, glyph quality or licensing.

## Cross-stage contract

Use a single mathematical model for data, label, equation and narration.
For every claim write premises, allowed parameter range, proof or derivation,
negative example and independent check. For dynamic geometry, model
singularities explicitly and verify screen-space mapping after axis transforms.
For statistics, distinguish exact distributions from stochastic examples,
record local RNG seed and never imply a simulated frequency proves convergence.
For calculus, distinguish secant/tangent and approximation/equality, handle
discontinuities, one-sided limits and endpoint domain. For primary counting,
the same object list must generate visible groups, labels and numbers. For
A-level, distinguish curriculum-specific conventions, radians, units and
complex-number branch/domain.

Every shot needs learning objective, claim ID, object lifecycle, timing,
subtitle, camera and explicit review checkpoint. Use a 9:16 portrait-safe
layout; moving camera/3D requires projected screen coordinates, not raw
world-space bbox. The runtime probe checks only registered 2D objects and
explicit non-overlap pairs; intended geometric intersections and parent-child
overlap are not errors. Record unique checkpoint labels per render.
Review the actual rendered transitions; low-resolution preview does not
certify final font readability.

## Production protection

Source and build identities are distinct; snapshot author files before render.
Outer cache fingerprints include runner and Skill plus environment observations,
but arbitrary outside imports, user-installed native libraries and local
font/TeX file changes cannot be assumed fully reproducible. Use only declared
local sources and a pinned rendering image for unattended production.
Trusted local code only: isolated working directory is NOT an OS sandbox.
Do not execute third-party Scene or generated Python with secrets accessible.
Failed checkpoints, incomplete receipts, cache tampering and corrupted media
are blocking; not_run is never pass. Do not automatically publish.
