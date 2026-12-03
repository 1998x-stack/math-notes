"""Primary depth audit regression checks."""
import sys, unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"tools"))
from catalog import load, note_dir, LANGUAGE_SLOTS, PLATFORM_SLOTS

class PrimaryDepth(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.byid={r["id"]:r for r in load()}

    def test_new_topics(self):
        for i in range(40,83):
            r=self.byid[f"SUP-PRI-{i:03d}"]
            self.assertEqual((r["stage"],r["kind"],r["grade"],r["term"],r["chapter"]),("primary","supplement",None,None,None))
            self.assertTrue(r["title_en"] and r["formulas"] and len(r["related_terms"])>=2)
            self.assertTrue(r["related_topic_ids"])
            self.assertEqual(r["math_review_status"],"not_reviewed")
            self.assertEqual(r["notes_status"],"pending")
            for lang in LANGUAGE_SLOTS:
                for platform in PLATFORM_SLOTS:
                    slot=note_dir(r)/lang/platform
                    self.assertTrue((slot/".gitkeep").exists() or (slot/"publication.json").exists())

    def test_math_regressions(self):
        for id, token in [("PRI-G04-S1-C03-002","10000"),("PRI-G03-S2-C04-003","1=3/3=5/5"),("PRI-G04-S2-C04-002","两个锐角顶点"),("PRI-G06-S2-C04-002","偶数个"),("PRI-G06-S2-C04-003","有限且基本结果等可能"),("PRI-G06-S1-C01-003","最小指数")]:
            r=self.byid[id]
            self.assertIn(token,r["description"]+" ".join(r["formulas"]))
        self.assertNotIn("100000",self.byid["PRI-G04-S1-C03-002"]["description"])
        self.assertEqual(250*40,10000)

if __name__=="__main__": unittest.main()
