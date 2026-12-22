"""Reading-edition regressions. No browser required for this suite."""
from pathlib import Path
import sys
import tempfile
import unittest

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from build_site import copy_reading_figures
from note_audit import editorial_checks, sample, separate_figures, styled
from note_queue import tasks, worker


class ReadingTests(unittest.TestCase):
    def test_absolute_value_and_scripts(self):
        card = '<article class="card layout-concept"><div class="content">{}</div><footer>'
        bad = '<p class="lead">√(a²)=</p><p class="lead">a</p><p class="lead">.</p>'
        self.assertEqual(editorial_checks(card.format(bad))["fragmented_lead"], [1])
        self.assertNotIn("fragmented_lead", editorial_checks(card.format('<p class="lead">√(a²)=|a|</p>')))
        self.assertEqual(editorial_checks(card.format("x^2"))["plain_scripts"], [1])
        self.assertNotIn("placeholder", editorial_checks(card.format("tan x is undefined here")))

    def test_fit_scopes_styles_without_rewriting_math(self):
        math = "<math><mo>|</mo><mi>x</mi><mo>|</mo></math>"
        card = '<article class="card layout-concept">' + math + "</article>"
        result = styled("<head></head>" + card * 2, {2: 3})
        self.assertEqual(result.count(math), 2)
        self.assertIn("</head>" + card, result)
        self.assertEqual(result.count('data-fit="3">'), 1)

    def test_sample_separates_two_grade_sixes(self):
        paths = [Path(f"notes/{stage}/g06/unit/{i}/zh-CN/xiaohongshu/note.html")
                 for stage in ("primary", "junior") for i in range(10)]
        picks = sample(paths, 17)
        self.assertEqual(picks, sample(reversed(paths), 17))
        self.assertEqual(len(set(picks)), 6)
        self.assertEqual(sum(p.parts[1] == "junior" for p in picks), 3)

    def test_worker_keeps_six_slots_together(self):
        slots = {(lang, platform): ({"layout": {"2": ["overflow"]}}, (["a"], []))
                 for lang in ("en", "zh-CN") for platform in ("wechat", "douyin", "xiaohongshu")}
        task, = tasks({"PRI-G01-S1-C01-001": slots})
        self.assertEqual(task["priority"], 0)
        self.assertEqual(task["worker"], worker(task["topic"]))
        self.assertEqual(len(set(task["issues"]["layout"])), 6)

    def test_figure_migration_and_strict_packaging(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            path = root / "note.html"
            target = root / "site"
            (root / "png").mkdir()
            target.mkdir()
            image = root / "png/fig-01.png"
            Image.new("RGB", (8, 8)).save(image)
            original = image.read_bytes()
            text = '<img src="png/fig-01.png" alt="triangle">'
            with self.assertRaises(ValueError):
                separate_figures(path, "")
            moved = separate_figures(path, text)
            self.assertEqual(separate_figures(path, moved), moved)
            self.assertFalse(image.exists())
            copy_reading_figures(path, moved, target)
            self.assertEqual((target / "figures/fig-01.png").read_bytes(), original)
            for bad in ("", '<img src="../fig-01.png">', '<img src="figures/fig-02.png">'):
                with self.assertRaises(ValueError):
                    copy_reading_figures(path, bad, target)
            (root / "figures/fig-01.png").write_bytes(b"corrupt")
            with self.assertRaises(OSError):
                copy_reading_figures(path, moved, target)

    def test_inline_layout_attributes_keep_card_text(self):
        from note_queue import signals
        card = '<article class="card layout-cover"><div class="content" style="gap:16px">TODO</div><footer>'
        self.assertEqual(signals(card)[0], ["TODO</div>"])
        self.assertEqual(editorial_checks(card)["placeholder"], [1])
