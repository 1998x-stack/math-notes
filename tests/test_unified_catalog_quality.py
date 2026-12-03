"""Unified catalog quality regression checks."""
import json
import sys
import unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from catalog import load
from catalog_quality import inspect

class UnifiedCatalogQuality(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = load()
        cls.byid = {r["id"]: r for r in cls.rows}
        cls.summary = inspect(cls.rows)

    def test_current_catalog_report_counts(self):
        report = json.loads((ROOT / "data/review-report.json").read_text(encoding="utf-8"))
        self.assertEqual(report["record_count"], len(self.rows))
        self.assertEqual(report["by_group"], self.summary["by_group"])
        self.assertEqual(report["by_domain"], self.summary["by_domain"])
        self.assertEqual(len(set(report["new_ids"])), report["added"])
        self.assertTrue(set(report["new_ids"]) <= set(self.byid))
        self.assertEqual(len(self.rows) - report["baseline_count"], report["added"])

    def test_reference_completeness(self):
        for field in ("descriptions", "formula_or_property_references", "related_terms", "english_titles"):
            self.assertEqual(self.summary["missing"][field], [], field)
        for r in self.rows:
            self.assertEqual(r["notes_status"], "pending")

    def test_reconciled_title_groups_are_retained(self):
        audit = json.loads((ROOT / "data/research/unified-2026-12-03/audit.json").read_text(encoding="utf-8"))
        for group in audit["same_stage_title_groups"]:
            ids = {r["id"] for r in group["records"]}
            for id in ids:
                self.assertTrue(ids - {id} <= set(self.byid[id]["related_topic_ids"]))
        for change in audit["changes"]:
            self.assertIn(change["id"], self.byid)

    def test_targeted_boundary_examples(self):
        monge = " ".join(self.byid["EXT-GEO-monge-circle"]["formulas"])
        self.assertIn("x₀²+y₀²=a²+b²", monge)
        self.assertIn("竖直切线", monge)
        self.assertIn("标准主持人规则", " ".join(self.byid["EXT-EXP-monty-hall"]["formulas"]))
        self.assertIn("σ>0", " ".join(self.byid["SUP-SEN-028"]["formulas"]))
        self.assertIn("p=0或1", " ".join(self.byid["SUP-SEN-026"]["formulas"]))

    def test_primary_model_boundaries(self):
        weighing = self.byid["PRI-G05-S2-C06-002"]
        self.assertIn("已知其偏轻或偏重", weighing["description"])
        self.assertIn("偏差方向未知", weighing["description"])
        self.assertIn("⌈log₃ n⌉", " ".join(weighing["formulas"]))
        phone = self.byid["PRI-G05-S2-C06-003"]
        self.assertIn("下一分钟", phone["description"])
        self.assertIn("⌈log₂(n+1)⌉", " ".join(phone["formulas"]))

if __name__ == "__main__":
    unittest.main()
