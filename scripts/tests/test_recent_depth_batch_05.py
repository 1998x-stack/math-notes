"""Batch 05: verify bilingual recovery drafts without changing production state."""
import json
import unittest
from pathlib import Path
from statistics import median
from scripts.bundle import validate_bundle
from scripts.semantic_parity import conflicts

ROOT = Path(__file__).resolve().parents[1] / "recovery_candidates"

class Batch05Tests(unittest.TestCase):
    def load(self, topic, stage):
        bundle = json.loads((ROOT / (topic + ".json")).read_text(encoding="utf-8"))
        validate_bundle(bundle, {"routing": {"stage": stage, "mode": "student-feed", "content_type": "notes"}})
        self.assertFalse(conflicts(bundle))
        return bundle

    def test_box_plot(self):
        data = [2,4,5,7,9,10,12,15]
        five = [min(data), median(data[:4]), median(data), median(data[4:]), max(data)]
        self.assertEqual(five, [2,4.5,8,11,15])
        self.assertEqual(five[3]-five[1], 6.5)
        for lang, deck in self.load("SUP-JUN-008", "middle-school").items():
            cards = deck["cards"]
            self.assertEqual(cards[2]["figure_scene"]["objects"][0]["five"], five)
            self.assertIn("下半" if lang == "zh-CN" else "lower", cards[1]["blocks"][1]["text"])
            self.assertIn("仅在" if lang == "zh-CN" else "Under the min/max", cards[4]["takeaway"])
            self.assertEqual(cards[5]["question_id"], cards[6]["answer_to"])

    def test_truncated_axis(self):
        self.assertEqual((100-80)/(90-80), 2)
        self.assertEqual(100-90, 10)
        for lang, deck in self.load("SUP-PRI-033", "primary").items():
            cards = deck["cards"]
            scene = cards[1]["figure_scene"]
            self.assertFalse(scene["axes"])
            points = {o["id"]: o["y"] for o in scene["objects"] if o["kind"]=="point"}
            heights = [max(points[p] for p in o["points"])-min(points[p] for p in o["points"]) for o in scene["objects"] if o["kind"]=="polygon"]
            self.assertEqual(heights, [9,10,1,2])
            self.assertIn("右轴从80起" if lang == "zh-CN" else "Right axis starts at 80", cards[1]["caption"])
            self.assertEqual(cards[3]["question_id"], cards[4]["answer_to"])

if __name__ == "__main__":
    unittest.main()
