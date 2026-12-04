"""Real Manim/TeX/Pango/FFmpeg end-to-end test, explicitly enabled in CI.

Only renders the trusted fixture authored here; never renders repository lessons.
The test exercises the actual pipeline, not a mock, and never publishes.
"""
import json
import os
from pathlib import Path
import subprocess
import shutil
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from scripts.video import core
from scripts.video.render import render

SCENE = r'''
from manim import *
from runtime_probe import assert_checkpoint

class Lesson(Scene):
    def construct(self):
        title = Text("数学动画", font="Noto Sans CJK SC", font_size=36).move_to(UP * 5)
        equation = MathTex(r"x^2", font_size=48).move_to(DOWN * 5)
        tracker = ValueTracker(-2)
        point = Dot([tracker.get_value(), 0, 0], color=YELLOW)
        point.add_updater(lambda m: m.move_to([tracker.get_value(), 0, 0]))
        self.play(FadeIn(title), Write(equation), FadeIn(point), run_time=0.4)
        def check(label, obj, x):
            assert_checkpoint(self, label, {"title": title, "equation": equation, "point": obj},
                              expected_centers={"point": (x, 0)},
                              non_overlap_pairs=[("title", "equation"), ("title", "point")])
        check("initial", point, -2)
        self.play(tracker.animate.set_value(0), run_time=0.4)
        check("middle", point, 0)
        self.play(tracker.animate.set_value(2), run_time=0.4)
        check("end_motion", point, 2)
        point.clear_updaters()
        new = Square(side_length=0.35, color=GREEN).move_to(point)
        self.play(ReplacementTransform(point, new), run_time=0.4)
        check("replacement", new, 2)
        self.wait(0.3)
'''

@unittest.skipUnless(os.getenv("MATH_NOTES_REAL_MANIM") == "1", "opt-in actual Manim environment")
class RealManim(unittest.TestCase):
    def test_real_preview_reuse_and_final(self):
        from PIL import Image, ImageChops, ImageStat
        from io import BytesIO
        topic = {"id": "JUN-G07-S1-C09-001", "stage": "junior", "kind": "curriculum",
                 "title": "Trusted render fixture", "grade": 7, "unit": "Test"}
        actual_skill = core.SKILL
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            skill = root / ".pi/skills/manim-video-production"
            shutil.copytree(actual_skill, skill, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
            with patch.object(core, "ROOT", root), patch.object(core, "STATE", root / "scripts/state/video-v1"), \
                 patch.object(core, "catalog_module", return_value=SimpleNamespace(group=lambda _: "junior/g07", load=lambda: [topic])), \
                 patch.object(core, "SKILL", skill):
                core.scaffold(topic)
                folder = core.video_dir(topic)
                (folder / "scene.py").write_text(SCENE, encoding="utf-8")
                preview = render(topic, scene_class="Lesson", timeout=240)
                self.assertEqual(preview["state"], "rendered")
                video = root / preview["video"]
                receipt = json.loads((root / preview["receipt"]).read_text())
                self.assertEqual(receipt["complete_decode"], "pass")
                self.assertEqual(receipt["checkpoints"]["labels"],
                                 ["initial", "middle", "end_motion", "replacement"])
                def frame(at):
                    data = subprocess.check_output(
                        ["ffmpeg", "-v", "error", "-ss", str(at), "-i", str(video),
                         "-frames:v", "1", "-f", "image2pipe", "-vcodec", "png", "-"],
                        timeout=30)
                    return Image.open(BytesIO(data)).convert("RGB")
                a, b = frame(0.45), frame(1.15)
                self.assertEqual(a.size, (270, 480))
                self.assertGreater(max(ImageStat.Stat(a).stddev), 3)
                self.assertIsNotNone(ImageChops.difference(a, b).getbbox())
                self.assertEqual(render(topic, scene_class="Lesson", timeout=240)["state"], "reused")
                final = render(topic, profile_name="final", scene_class="Lesson", timeout=240)
                self.assertEqual(final["state"], "rendered")
                self.assertEqual((final["ffprobe"]["width"], final["ffprobe"]["height"]), (1080, 1920))
                self.assertEqual(final["ffprobe"]["fps"], 30)
                self.assertEqual(core.read_json(folder / "publication.json")["status"], "draft")
                self.assertEqual(len(core.verify(topic)["builds"]), 2)
                print("REAL_RENDER PASS preview=270x480@15 final=1080x1920@30 "
                      "CJK+MathTex+updater+ReplacementTransform+four checkpoints+complete decode+cache reuse")


if __name__ == "__main__":
    unittest.main()
