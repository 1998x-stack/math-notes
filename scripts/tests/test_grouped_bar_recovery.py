import json
import unittest
from pathlib import Path
from scripts.bundle import validate_bundle
from scripts.semantic_parity import conflicts

class GroupedBarRecovery(unittest.TestCase):
    def test_draft(self):
        p=Path(__file__).resolve().parents[1]/"recovery_candidates"/"PRI-G04-S1-C06-001.json"
        bundle=json.loads(p.read_text(encoding="utf-8"))
        validate_bundle(bundle, {"routing":{"stage":"primary","mode":"student-feed","content_type":"notes"}})
        self.assertFalse(conflicts(bundle))
        for deck in bundle.values():
            cards=deck["cards"]
            practice=cards[3]["figure_spec"]
            self.assertTrue(practice["question"])
            self.assertEqual(practice["a1"]-practice["a2"],6)
            self.assertNotEqual(abs(practice["b1"]-practice["b2"]),6)
            self.assertEqual(practice["tick_step"],2)
            self.assertEqual(cards[3]["question_id"],cards[4]["answer_to"])
            self.assertEqual(cards[5]["question_id"],cards[6]["answer_to"])
