import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import pi_repair as runner
from build_site import copy_reading_figures
from note_queue import worker


class RepairTests(unittest.TestCase):
    def test_only_known_prose(self):
        decks = {(lang, platform): {"cards": [{"lead": "old", "formula": "<math/>"}]}
                 for lang in runner.LANGS for platform in ("wechat", "douyin", "xiaohongshu")}
        runner.apply_changes(decks, {"en.1.lead": "new", "zh-CN.1.lead": "新"})
        for (lang, _), deck in decks.items():
            self.assertEqual(deck["cards"][0]["lead"], "new" if lang == "en" else "新")
        for key in ("en.1.formula", "en.0.lead", "../file", "en.1.cue"):
            with self.assertRaises(ValueError):
                runner.apply_changes(decks, {key: "bad"})
        with self.assertRaises(ValueError):
            runner.apply_changes(decks, {"en.1.lead": "<script>bad</script>"})

    def test_retain_auxiliary_figure_and_reject_hash_drift(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / "figures").mkdir()
            (root / "out").mkdir()
            img = root / "figures/fig-01.png"
            Image.new("RGB", (16, 16)).save(img)
            page = root / "note.html"
            page.write_text('<img src="figures/fig-01.png" alt="x &lt; y">')
            runner.preserve_figures(root)
            page.write_text("<main></main>")
            result = copy_reading_figures(page, page.read_text(), root / "out")
            self.assertEqual(result[0]["alt"], "x < y")
            Image.new("RGB", (32, 32)).save(img)
            with self.assertRaises(ValueError):
                copy_reading_figures(page, page.read_text(), root / "out")

    def test_snapshot_shards(self):
        jobs = runner.queue()
        self.assertEqual(len(jobs), len(set(x["topic"] for x in jobs)))
        self.assertTrue(all(worker(x["topic"]) == x["worker"] for x in jobs))

    def test_failed_push_retains_pending(self):
        with tempfile.TemporaryDirectory() as d, patch.object(runner, "STATE", Path(d)), \
                patch.object(runner, "push", side_effect=RuntimeError("offline")):
            journal = Path(d) / "pending.json"
            journal.write_text(json.dumps({"topic": "one"}))
            with self.assertRaises(RuntimeError):
                runner.confirm("one")
            self.assertTrue(journal.exists())

    def test_prose_token_gate_after_skill_check(self):
        decks = {(lang, "xiaohongshu"): {"cards": [{"lead": lead}]}
                 for lang, lead in (("zh-CN", "用 30°、45°、60°"), ("en", "Use special angles"))}
        with patch.object(runner, "check"):
            with self.assertRaisesRegex(ValueError, "mismatches"):
                runner.parity(decks)
            decks["en", "xiaohongshu"]["cards"][0]["lead"] = "Use 30°, 45°, 60°"
            runner.parity(decks)
