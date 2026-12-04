"""Video pipeline regression: idempotency, no overwrite, source invalidation.

The mocked renderer writes diagnostic bytes; these tests DO NOT assert that a
real Manim render, mathematical proof, or ffprobe review was performed.
"""
import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from scripts.video import core
from scripts.video import render as engine


class VideoTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.topic = {
            "id": "JUN-G07-S1-C09-001", "stage": "junior", "kind": "curriculum",
            "title": "Test lesson", "grade": 7, "unit": "Algebra",
        }
        self.patches = [
            patch.object(engine.runtime, "signature", return_value={"runtime": "test"}),
            patch.object(engine.runtime, "decode_video"),
            patch.object(core, "ROOT", self.root),
            patch.object(core, "STATE", self.root / "scripts/state/video-v1"),
            patch.object(core, "SKILL", self.root / ".pi/skills/manim-video-production"),
            patch.object(core, "catalog_module", return_value=SimpleNamespace(group=lambda _: "junior/g07", load=lambda: [self.topic])),
        ]
        for p in self.patches:
            p.start()
            self.addCleanup(p.stop)
        core.SKILL.mkdir(parents=True)
        (core.SKILL / "SKILL.md").write_text("test skill", encoding="utf-8")

    def draft(self):
        result = core.scaffold(self.topic)
        folder = core.video_dir(self.topic)
        (folder / "scene.py").write_text("class Lesson:\n    pass\n", encoding="utf-8")
        return result, folder

    def test_scaffold_reuses_but_never_recreates_stale_or_incomplete(self):
        initial = core.scaffold(self.topic)
        self.assertEqual(initial["state"], "created")
        folder = core.video_dir(self.topic)
        (folder / "storyboard.md").write_text("human draft", encoding="utf-8")
        self.assertEqual(core.scaffold(self.topic)["state"], "reused")
        self.assertEqual((folder / "storyboard.md").read_text(), "human draft")
        changed = dict(self.topic, title="new content")
        with self.assertRaises(core.Blocked):
            core.scaffold(changed)
        self.assertEqual((folder / "storyboard.md").read_text(), "human draft")
        (folder / "input.json").unlink()
        with self.assertRaises(core.Blocked):
            core.scaffold(self.topic)

    def test_materials_include_scene_and_exclude_review_output(self):
        _, folder = self.draft()
        first = core.materials(folder)
        (folder / "review.md").write_text("review", encoding="utf-8")
        (folder / "evidence/sample.txt").write_text("evidence", encoding="utf-8")
        self.assertEqual(first, core.materials(folder))
        (folder / "scene.py").write_text("class Lesson:\n    test = 1\n", encoding="utf-8")
        self.assertNotEqual(first, core.materials(folder))
        self.assertEqual(core.status(self.topic)["status"], "draft")

    def test_render_reuses_exact_completed_cache_and_invalidates_changes(self):
        _, folder = self.draft()
        calls = []

        def fake_run(command, **kwargs):
            calls.append(command)
            media = Path(command[command.index("--media_dir") + 1])
            (media / "videos").mkdir(parents=True)
            (media / "videos/lesson.mp4").write_bytes(b"MOCK, not a real video")
            return SimpleNamespace(returncode=0)

        def fake_probe(video, profile):
            return {"width": profile["width"], "height": profile["height"],
                    "fps": profile["fps"], "duration_seconds": 2.0, "audio_stream_count": 0}

        with patch.object(engine, "tool_version", return_value="test-v1"), \
             patch.object(engine, "media_probe", side_effect=fake_probe), \
             patch.object(engine.runtime, "run_process", side_effect=fake_run):
            first = engine.render(self.topic, scene_class="Lesson")
            self.assertEqual(first["state"], "rendered")
            second = engine.render(self.topic, scene_class="Lesson")
            self.assertEqual(second["state"], "reused")
            self.assertEqual(len(calls), 1)
            self.assertEqual(core.verify(self.topic)["builds"][0]["status"], "reusable")
            (folder / "scene.py").write_text("class Lesson:\n    pass\n# changed\n", encoding="utf-8")
            self.assertEqual(core.verify(self.topic)["builds"][0]["status"], "stale")
            third = engine.render(self.topic, scene_class="Lesson")
            self.assertEqual(third["state"], "rendered")
            self.assertNotEqual(first["build_id"], third["build_id"])
            self.assertEqual(len(calls), 2)
            old = self.root / first["video"]
            self.assertTrue(old.is_file())

    def test_tampered_cache_blocks_instead_of_replacing(self):
        _, _ = self.draft()

        def fake_run(command, **kwargs):
            media = Path(command[command.index("--media_dir") + 1])
            media.mkdir(parents=True, exist_ok=True)
            (media / "lesson.mp4").write_bytes(b"old")
            return SimpleNamespace(returncode=0)

        with patch.object(engine, "tool_version", return_value="test-v1"), \
             patch.object(engine, "media_probe", return_value={
                 "width": 270, "height": 480, "fps": 15, "duration_seconds": 2.0,
                 "audio_stream_count": 0,
             }), patch.object(engine.runtime, "run_process", side_effect=fake_run):
            first = engine.render(self.topic, scene_class="Lesson")
            vid = self.root / first["video"]
            vid.write_bytes(b"tampered")
            with self.assertRaises(core.Blocked):
                engine.render(self.topic, scene_class="Lesson")
            self.assertEqual(vid.read_bytes(), b"tampered")
            with self.assertRaises(core.Blocked):
                core.verify(self.topic)
            # Even when new sources make the old build stale, tampered old
            # evidence must remain a hard block rather than silently pass verify.
            vid.write_bytes(b"old")
            folder = core.video_dir(self.topic)
            (folder / "scene.py").write_text(
                "class Lesson:\n    pass\n# next version\n", encoding="utf-8")
            (self.root / first["receipt"]).with_name("render.log").write_bytes(b"bad log")
            with self.assertRaises(core.Blocked):
                core.verify(self.topic)

    def test_unsealed_cache_and_orphan_are_not_missing(self):
        _, folder = self.draft()
        path = core.cache_base(self.topic, "zh-CN", "douyin", "preview") / ("a" * 64)
        path.mkdir(parents=True)
        (path / "video.mp4").write_bytes(b"unsealed")
        self.assertEqual(core.status(self.topic)["builds"][0]["status"], "blocked")
        with self.assertRaises(core.Blocked):
            core.verify(self.topic)
        import shutil
        shutil.rmtree(folder)
        self.assertEqual(core.status(self.topic)["status"], "blocked")

    def test_scaffold_and_render_share_edition_lock(self):
        with core.edition_lock(self.topic, "zh-CN", "douyin"):
            with self.assertRaises(core.Blocked):
                core.scaffold(self.topic)

    def test_boundary_ancestor_symlink_is_blocked(self):
        target = self.root / "other"
        target.mkdir()
        (self.root / "scripts").symlink_to(target, target_is_directory=True)
        with self.assertRaises(core.Blocked):
            core.cache_base(self.topic, "zh-CN", "douyin", "preview")

    def test_runtime_environment_changes_invalidate_build(self):
        _, folder = self.draft()
        calls = []
        def fake_run(command, **kwargs):
            calls.append(command)
            media = Path(command[command.index("--media_dir") + 1])
            media.mkdir(parents=True)
            (media / "lesson.mp4").write_bytes(b"synthetic")
            return SimpleNamespace(returncode=0)
        with patch.object(engine, "tool_version", return_value="test-v1"), \
             patch.object(engine, "media_probe", return_value={
                 "width": 270, "height": 480, "fps": 15, "duration_seconds": 2.0,
                 "audio_stream_count": 0}), \
             patch.object(engine.runtime, "run_process", side_effect=fake_run):
            first = engine.render(self.topic, scene_class="Lesson")
            with patch.object(engine.runtime, "signature", return_value={"runtime": "changed"}):
                second = engine.render(self.topic, scene_class="Lesson")
            self.assertNotEqual(first["build_id"], second["build_id"])
            self.assertEqual(len(calls), 2)

    def test_malformed_runtime_checkpoint_is_not_a_pass(self):
        log = self.root / "checkpoint.jsonl"
        self.assertEqual(engine.runtime.checkpoints(log)["status"], "not_run")
        log.write_text('{"checkpoint":"fake","status":"pass","findings":[]}\n')
        with self.assertRaises(core.Blocked):
            engine.runtime.checkpoints(log)
        log.write_text('{"checkpoint":"overflow","status":"fail","findings":[{"code":"OVERFLOW"}]}\n')
        with self.assertRaises(core.Blocked):
            engine.runtime.checkpoints(log)

    def test_explicit_recovery_archives_unsealed_without_rebuilding(self):
        from scripts.video.recovery import recover
        _, folder = self.draft()
        base = core.cache_base(self.topic, "zh-CN", "douyin", "preview")
        abandoned = base / ".incomplete-test"
        abandoned.mkdir(parents=True)
        (abandoned / "render.log").write_text("crash evidence")
        self.assertEqual(core.status(self.topic)["builds"][0]["status"], "interrupted_or_active")
        with self.assertRaises(core.Blocked):
            core.verify(self.topic)
        result = recover(self.topic)
        self.assertEqual(len(result["archived"]), 1)
        self.assertEqual((self.root / result["archived"][0] / "render.log").read_text(), "crash evidence")
        self.assertFalse(abandoned.exists())
        self.assertEqual(recover(self.topic)["archived"], [])

    def test_sealed_but_unpromoted_build_is_recovered_without_rerender(self):
        from scripts.video.recovery import recover
        _, _ = self.draft()
        calls = []
        def fake_run(command, **kwargs):
            calls.append(command)
            media = Path(command[command.index("--media_dir") + 1])
            media.mkdir(parents=True)
            (media / "lesson.mp4").write_bytes(b"sealed media fixture")
            return SimpleNamespace(returncode=0)
        import os
        original_rename = os.rename
        def interrupt_promotion(source, target):
            if Path(source).name.startswith(".incomplete-"):
                raise OSError("injected crash after receipt before rename")
            return original_rename(source, target)
        with patch.object(engine, "tool_version", return_value="test-v1"), \
             patch.object(engine, "media_probe", return_value={
                 "width": 270, "height": 480, "fps": 15, "duration_seconds": 2.0,
                 "audio_stream_count": 0}), \
             patch.object(engine.runtime, "run_process", side_effect=fake_run):
            with patch.object(engine.os, "rename", side_effect=interrupt_promotion):
                with self.assertRaises(OSError):
                    engine.render(self.topic, scene_class="Lesson")
            self.assertEqual(len(calls), 1)
            restored = recover(self.topic)
            self.assertEqual(len(restored["promoted"]), 1)
            self.assertEqual(restored["blocked"], [])
            self.assertEqual(engine.render(self.topic, scene_class="Lesson")["state"], "reused")
            self.assertEqual(len(calls), 1)

    def test_mid_render_author_change_blocks_sealing(self):
        _, folder = self.draft()
        def change_source(command, **kwargs):
            self.assertNotEqual(Path(kwargs["cwd"]), folder)
            media = Path(command[command.index("--media_dir") + 1])
            media.mkdir(parents=True)
            (media / "lesson.mp4").write_bytes(b"mock")
            (folder / "storyboard.md").write_text("changed during rendering")
            return SimpleNamespace(returncode=0)
        with patch.object(engine, "tool_version", return_value="test-v1"), \
             patch.object(engine, "media_probe", return_value={
                 "width": 270, "height": 480, "fps": 15, "duration_seconds": 2.0,
                 "audio_stream_count": 0}), \
             patch.object(engine.runtime, "run_process", side_effect=change_source):
            with self.assertRaises(core.Blocked):
                engine.render(self.topic, scene_class="Lesson")
        self.assertEqual(core.status(self.topic)["builds"], [])
        self.assertTrue(list((core.STATE / "failures").rglob("failure.json")))

    def test_false_published_claim_is_not_reported_as_published(self):
        _, folder = self.draft()
        manifest = core.read_json(folder / "publication.json")
        manifest["status"] = "published"
        core.write_json(folder / "publication.json", manifest)
        self.assertEqual(core.status(self.topic)["status"], "blocked")

    def test_published_edition_is_write_protected(self):
        _, folder = self.draft()
        p = json.loads((folder / "publication.json").read_text())
        p["status"] = "published"
        core.write_json(folder / "publication.json", p)
        with self.assertRaises(core.Blocked):
            engine.render(self.topic, scene_class="Lesson")

    def test_symlink_source_blocked(self):
        _, folder = self.draft()
        source = folder / "scene.py"
        source.unlink()
        source.symlink_to(core.SKILL / "SKILL.md")
        with self.assertRaises(core.Blocked):
            core.materials(folder)


class MirroredSkillsTest(unittest.TestCase):
    def test_video_skills_match_exactly_in_both_hosts(self):
        root = Path(__file__).resolve().parents[1]
        for name in ("manim-video-production", "curriculum-prompt-suite"):
            pi = root / ".pi/skills" / name
            claude = root / ".claude/skills" / name
            self.assertTrue((pi / "SKILL.md").is_file())
            sources = {
                x.relative_to(pi).as_posix(): x.read_bytes()
                for x in pi.rglob("*") if x.is_file() and "__pycache__" not in x.parts
            }
            targets = {
                x.relative_to(claude).as_posix(): x.read_bytes()
                for x in claude.rglob("*") if x.is_file() and "__pycache__" not in x.parts
            }
            self.assertEqual(sources, targets)
            self.assertIn("references/math-notes-integration.md", sources)


if __name__ == "__main__":
    unittest.main()
