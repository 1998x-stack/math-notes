"""Regression checks for the second catalog coverage pass."""
import json
import sys
import unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"tools"))
from catalog import load, note_dir, views, LANGUAGE_SLOTS, PLATFORM_SLOTS

class CatalogRoundTwo(unittest.TestCase):
    def test_round_two_records_and_slots(self):
        rows=load()
        byid={r["id"]:r for r in rows}
        audit=json.loads((ROOT/"data/research/2026-12-03-round-2/audit.json").read_text(encoding="utf-8"))
        self.assertEqual(len(audit["new_ids"]),22)
        self.assertEqual(len(set(audit["new_ids"])),22)
        self.assertEqual(audit["slots_added"],132)
        for rid in audit["new_ids"]:
            r=byid[rid]
            with self.subTest(topic=rid):
                self.assertTrue(r["title_en"] and r["description"] and r["formulas"])
                self.assertIsNone(r["grade"])
                self.assertEqual(r["math_review_status"],"not_reviewed")
                self.assertEqual(r["source"]["kind"],"editorial_syllabus_extension")
                # The round-two snapshot began without prerequisites; the later
                # 9709 depth audit explicitly proposes reciprocal edges.
                if r["kind"] != "a_level":
                    self.assertFalse(r["prerequisite_ids"])
                else:
                    for pre in r["prerequisite_ids"]:
                        self.assertIn(rid, byid[pre]["successor_ids"])
                self.assertTrue((note_dir(r)/"README.md").is_file())
                for lang in LANGUAGE_SLOTS:
                    for platform in PLATFORM_SLOTS:
                        slot=note_dir(r)/lang/platform
                        self.assertTrue((slot/".gitkeep").is_file() or (slot/"publication.json").is_file())
        self.assertIn("Range(g)⊆Dom(f)"," ".join(byid["ALE-P1-C02-02"]["formulas"]))
        self.assertIn("未知 σ"," ".join(byid["ALE-S2-C04-04"]["formulas"]))
        self.assertIn("g(c)=0"," ".join(byid["ALE-P3-C08-01"]["formulas"]))
        views(rows)
