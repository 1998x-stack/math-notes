"""Junior expansion regression checks; historical audit remains immutable."""
import json
import sys
import unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"tools"))
from catalog import load, note_dir, LANGUAGE_SLOTS, PLATFORM_SLOTS, views

class JuniorDepth(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows=load()
        cls.byid={r["id"]:r for r in cls.rows}
        cls.audit=json.loads((ROOT/"data/research/2026-12-03/junior-depth-audit.json").read_text(encoding="utf-8"))

    def test_new_topics_and_scaffold(self):
        self.assertEqual(len(self.audit["new_ids"]),45)
        for rid in self.audit["new_ids"]:
            r=self.byid[rid]
            with self.subTest(rid=rid):
                self.assertEqual((r["stage"],r["kind"]),("junior","supplement"))
                self.assertEqual((r["grade"],r["term"],r["chapter"]),(None,None,None))
                self.assertEqual(r["math_review_status"],"not_reviewed")
                self.assertTrue(r["title_en"] and r["description"] and r["formulas"] and len(r["related_terms"])>=2)
                self.assertEqual(r["source"]["kind"],"editorial_syllabus_extension")
                self.assertTrue((note_dir(r)/"README.md").is_file())
                for lang in LANGUAGE_SLOTS:
                    for platform in PLATFORM_SLOTS:
                        slot=note_dir(r)/lang/platform
                        self.assertTrue((slot/".gitkeep").is_file() or (slot/"publication.json").is_file())

    def test_corrected_boundaries(self):
        for rid, token in [("JUN-G07-S1-C10-003","x≠−1"),("JUN-G08-S1-C19-005","角内部"),("JUN-G09-S2-C27-003","非直径"),("JUN-G09-S2-C27-009","重合"),("JUN-G09-S1-C24-008","b≠0"),("JUN-G09-S1-C26-008","端点"),("JUN-G09-S2-C28-007","偏差")]:
            r=self.byid[rid]
            self.assertIn(token,r["description"]+" ".join(r["formulas"]))
        views(self.rows)
