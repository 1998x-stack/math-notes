"""Expanding catalog audit: provenance, scope and structural regressions."""
import json
import sys
import unittest
from pathlib import Path
from collections import Counter

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"tools"))
from catalog import load, group, views, note_dir, LANGUAGE_SLOTS, PLATFORM_SLOTS, language_slot, variant_id
from validate_schema import publication_errors

class CatalogExpansionChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows=load()
        cls.byid={r["id"]:r for r in cls.rows}
        cls.new=[r for r in cls.rows if (
            (r["id"].startswith("SUP-CRS-") and int(r["id"].split("-")[-1])<=10) or
            (r["id"].startswith("SUP-PRI-") and 12<=int(r["id"].split("-")[-1])<=35) or
            (r["id"].startswith("SUP-JUN-") and 9<=int(r["id"].split("-")[-1])<=32) or
            (r["id"].startswith("SUP-SEN-") and 36<=int(r["id"].split("-")[-1])<=59)
        )]

    def test_counts_and_stable_legacy_ids(self):
        self.assertGreaterEqual(len(self.rows),956)
        self.assertEqual(len(self.byid),len(self.rows))
        self.assertEqual(len(self.new),82)
        self.assertIn("SEN-G11-S2-C13-004",self.byid)
        self.assertIn("ALE-P1-C01-01",self.byid)
        self.assertEqual(Counter(group(r) for r in self.new),{
            "primary/supplement":24,
            "junior/supplement":24,
            "senior/supplement":24,
            "cross-level/supplement":10
        })
        report=json.loads((ROOT/"data/review-report.json").read_text(encoding="utf-8"))
        self.assertEqual(report["record_count"],len(self.rows))
        self.assertEqual(report["baseline_count"],661)
        self.assertEqual(report["added"],len(self.rows)-661)
        self.assertEqual(len(report["new_ids"]),report["added"])
        self.assertEqual(sum(report["by_domain"].values()),len(self.rows))
        self.assertEqual(sum(report["by_group"].values()),len(self.rows))
        self.assertEqual(set(r["id"] for r in self.new) & set(report["new_ids"]),set(r["id"] for r in self.new))
        imported=json.loads((ROOT/"data/import-report.json").read_text(encoding="utf-8"))
        self.assertEqual(imported["total"],661)

    def test_editorial_scope_and_no_false_publication(self):
        for r in self.new:
            with self.subTest(topic=r["id"]):
                self.assertTrue(r["title"] and r["title_en"])
                self.assertGreaterEqual(len(r["description"].strip()),28)
                self.assertTrue(r["formulas"] and all(x.strip() for x in r["formulas"]))
                self.assertGreaterEqual(len(r["related_terms"]),2)
                self.assertEqual(r["math_review_status"],"not_reviewed")
                self.assertEqual(r["classification_status"],"proposed")
                self.assertEqual(r["notes_status"],"pending")
                self.assertEqual(r["dependency_status"],"unreviewed")
                self.assertEqual(r["source"]["kind"],"editorial_syllabus_extension")
                self.assertEqual(r["source"]["state"],"planned")
                self.assertIsNone(r["source"]["commit"])
                self.assertTrue(r["source"]["url"].startswith("https://www.moe.gov.cn/"))
                self.assertIsNone(r["grade"])
                self.assertIsNone(r["term"])
                self.assertIsNone(r["chapter"])
                self.assertFalse(r["prerequisite_ids"])
                self.assertFalse(r["successor_ids"])

    def test_workspaces_and_six_edition_slots(self):
        # The catalog defines slots, not a permanent empty-workspace state.
        # Production must be able to populate a slot without invalidating its
        # original curriculum/provenance assertions.
        for r in self.new:
            folder=note_dir(r)
            with self.subTest(topic=r["id"]):
                self.assertTrue((folder/"README.md").is_file())
            for lang in LANGUAGE_SLOTS:
                for platform in PLATFORM_SLOTS:
                    with self.subTest(topic=r["id"], language=lang, platform=platform):
                        slot=folder/lang/platform
                        publication=slot/"publication.json"
                        self.assertTrue(slot.is_dir())
                        if not publication.exists():
                            self.assertTrue((slot/".gitkeep").is_file())
                            continue
                        self.assertTrue(publication.is_file() and not publication.is_symlink())
                        record=json.loads(publication.read_text(encoding="utf-8"))
                        self.assertEqual(publication_errors(record),[])
                        self.assertEqual(record["topic_id"],r["id"])
                        self.assertEqual(record["platform"],platform)
                        self.assertEqual(language_slot(record["language"]),lang)
                        self.assertEqual(record["variant"],variant_id(platform,record["language"]))
                        # Incomplete drafts/reviewing slots are legitimate.
                        # Published slots must carry the full deliverable set;
                        # build_site independently checks PNG decode and hashes.
                        if record["status"]=="published":
                            for name in ("content.json","note.html","review.md","png/manifest.json"):
                                self.assertTrue((slot/name).is_file(),str(slot/name))

    def test_all_a_level_records_have_reference_formulas(self):
        rows=[r for r in self.rows if r["kind"]=="a_level"]
        self.assertGreaterEqual(len(rows),180)
        self.assertEqual(len([r for r in rows if r["formulas"]]),len(rows))
        self.assertEqual(len([r for r in rows if r["related_terms"]]),len(rows))
        self.assertTrue(all(r["math_review_status"]=="not_reviewed" for r in rows))
        self.assertTrue(all(r["notes_status"]=="pending" for r in rows))
        self.assertIn("dx/dt≠0",self.byid["ALE-P2-C04-03"]["formulas"][0])
        self.assertIn("z=0",self.byid["ALE-P3-C09-06"]["formulas"][0])
        self.assertIn("n>50",self.byid["ALE-S2-C01-03"]["formulas"][0])
        self.assertIn("n>1",self.byid["ALE-S2-C04-03"]["formulas"][0])

    def test_shanghai_grade_six_tracks_kept_separate(self):
        p=self.byid["PRI-G06-S1-C04-002"]
        j=self.byid["JUN-G06-S1-C04-002"]
        self.assertEqual(p["title"],j["title"])
        self.assertNotEqual(p["stage"],j["stage"])
        self.assertEqual(group(p),"primary/g06")
        self.assertEqual(group(j),"junior/g06")
        self.assertNotEqual(note_dir(p),note_dir(j))

    def test_research_provenance_and_backlog(self):
        path=ROOT/"data/research/2026-12-03"
        audit=json.loads((path/"catalog-audit.json").read_text(encoding="utf-8"))
        sources=json.loads((path/"source-register.json").read_text(encoding="utf-8"))
        backlog=json.loads((ROOT/"data/review-backlog.json").read_text(encoding="utf-8"))
        self.assertEqual(audit["total_catalog"],934)
        self.assertEqual(audit["planned_six_edition_slots"],5604)
        self.assertEqual(audit["a_level_existing_enriched"],143)
        self.assertTrue(any("Cambridge" in s["publisher"] for s in sources["sources"]))
        self.assertTrue(any("2025" in s["document"] for s in sources["sources"]))
        self.assertTrue(any("supplement" in x["scope"] for x in backlog["pending"]))
        self.assertTrue((path/"README.md").is_file())

    def test_derived_exports_consistent(self):
        views(self.rows)

if __name__=="__main__":unittest.main()
