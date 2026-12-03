"""Regression checks for the 9709 depth audit."""
import json, sys, unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"tools"))
from catalog import load, note_dir, LANGUAGE_SLOTS, PLATFORM_SLOTS
class ALevelDepth(unittest.TestCase):
    def test_depth_audit(self):
        audit=json.loads((ROOT/"data/research/2026-12-03/a-level-9709/audit.json").read_text(encoding="utf-8"))
        rows={r["id"]:r for r in load()}
        self.assertEqual(len(audit["new_ids"]),37)
        self.assertEqual(len(set(audit["new_ids"])),37)
        for id in audit["new_ids"]:
            r=rows[id]
            self.assertEqual(r["kind"],"a_level")
            self.assertIsNone(r["grade"])
            self.assertEqual(r["notes_status"],"pending")
            self.assertTrue(r["source"]["path"].startswith("9709 Mathematics syllabus 2026"))
            self.assertTrue(r["formulas"] and r["related_terms"] and r["title_en"])
            self.assertTrue((note_dir(r)/"README.md").is_file())
            for lang in LANGUAGE_SLOTS:
                for platform in PLATFORM_SLOTS:
                    slot=note_dir(r)/lang/platform
                    self.assertTrue((slot/".gitkeep").exists() or (slot/"publication.json").exists())
        for edge in audit["new_edges"]:
            self.assertIn(edge["from"],rows[edge["to"]]["prerequisite_ids"])
            self.assertIn(edge["to"],rows[edge["from"]]["successor_ids"])
        self.assertIn("Range(g)⊆Dom(f)",rows["ALE-P1-C02-02"]["formulas"][0])
        self.assertIn("g(c)=0",rows["ALE-P3-C08-01"]["formulas"][0])
        self.assertIn("大样本",rows["ALE-S2-C04-04"]["formulas"][0])
