"""Regression coverage for the domestic senior catalog depth review."""
import json
import sys
import unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from catalog import load, note_dir, LANGUAGE_SLOTS, PLATFORM_SLOTS, views

class SeniorDepth(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = load()
        cls.byid = {r["id"]: r for r in cls.rows}
        cls.audit = json.loads((ROOT / "data/research/2026-12-03/senior-depth-audit.json").read_text(encoding="utf-8"))

    def test_senior_additions(self):
        self.assertEqual(len(self.audit["added"]), 63)
        for topic in self.audit["added"]:
            r = self.byid[topic]
            self.assertEqual(r["kind"], "supplement")
            self.assertEqual(r["stage"], "senior")
            self.assertIsNone(r["grade"])
            self.assertIsNone(r["term"])
            self.assertIsNone(r["chapter"])
            self.assertTrue(r["title_en"] and r["description"] and r["formulas"])
            self.assertGreaterEqual(len(r["related_terms"]), 2)
            self.assertEqual(r["math_review_status"], "not_reviewed")
            self.assertEqual(r["notes_status"], "pending")
            self.assertTrue((note_dir(r) / "README.md").is_file())
            for language in LANGUAGE_SLOTS:
                for platform in PLATFORM_SLOTS:
                    slot = note_dir(r) / language / platform
                    self.assertTrue((slot / ".gitkeep").is_file() or (slot / "publication.json").is_file())
        views(self.rows)

    def test_corrected_formulas(self):
        for topic, needle in [["SEN-G11-S1-C09-004","a₁C₁₁+b₁C₁₂+c₁C₁₃"],["SEN-G11-S2-C11-004","|(k₁−k₂)/(1+k₁k₂)|"],["SEN-G11-S2-C12-008","焦点弦"],["SEN-G12-S1-C14-001","α≠β"],["SEN-G10-S2-C06-003","|ω|"],["SEN-G12-S2-C18-006","n−1"]]:
            self.assertIn(needle, " ".join(self.byid[topic]["formulas"]))

    def test_senior_supplement_formulas(self):
        for r in self.rows:
            if r["stage"] == "senior" and r["kind"] == "supplement":
                self.assertTrue(r["formulas"], r["id"])
        for topic in self.audit["enriched"]:
            self.assertTrue(self.byid[topic]["related_terms"], topic)

if __name__ == "__main__":
    unittest.main()
