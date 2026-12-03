"""P0 regression checks for mapping, formula inventory and graph."""
import json
import sys
import tempfile
import unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"tools"))
from catalog import load
from p0_audit import run, curriculum, graph, formula_inventory, read_json, evidence

class P0Audit(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows=load()
        cls.byid={r["id"]:r for r in cls.rows}

    def test_shanghai_crosswalk_preserves_legacy_and_candidate_status(self):
        data=read_json(ROOT/"data/curricula/shanghai-2026.json")
        mapping=curriculum(self.rows,data)
        byid={x["topic_id"]:x for x in mapping}
        self.assertEqual(len(data["books"]),25)
        self.assertEqual(len(mapping),len(self.rows))
        self.assertEqual(len(byid),len(self.rows))
        self.assertTrue(all(x["status"]!="verified" for x in mapping))
        self.assertTrue(all(x["status"]=="outside_shanghai_54_primary" for x in mapping if x["legacy"]["stage"]=="primary" and x["legacy"]["grade"]==6))
        x=byid["JUN-G06-S2-C05-006"]
        self.assertEqual(x["legacy"]["term"],2)
        self.assertEqual(x["candidates"][0]["book_id"],"SH54-G06-S1")
        self.assertEqual(x["candidates"][0]["chapter"],1)
        self.assertEqual(byid["SEN-G11-S2-C11-004"]["candidates"][0]["book_id"],"SH-HS-OPT-1")

    def test_every_formula_enumerated_but_not_certified(self):
        queue=formula_inventory(self.rows)
        ids=[x["formula_id"] for x in queue if x["formula_id"]]
        self.assertEqual(len(ids),sum(len(r["formulas"]) for r in self.rows))
        self.assertEqual(len(ids),len(set(ids)))
        self.assertEqual({x["topic_id"] for x in queue},set(self.byid))
        self.assertTrue(all(x["status"]=="pending_independent_review" for x in queue if x["formula_id"]))
        formula=" ".join(self.byid["SEN-G11-S2-C11-004"]["formulas"])
        self.assertIn("|(k₁−k₂)/(1+k₁k₂)|",formula)
        self.assertIn("x≠−1"," ".join(self.byid["JUN-G07-S1-C10-003"]["formulas"]))
        self.assertIn("aₚaᵣ"," ".join(self.byid["SEN-G11-S1-C07-003"]["formulas"]))

    def test_dependency_dag_and_evidence(self):
        g=graph(self.rows)
        order={rid:i for i,rid in enumerate(g["topological_order"])}
        self.assertEqual(len(order),len(self.rows))
        self.assertTrue(all(order[e["source"]]<order[e["target"]] for e in g["edges"]))
        self.assertTrue(all(e["kind"]=="candidate" for e in g["candidate_edges"]))
        self.assertFalse(any(e["source"].startswith("ALE-P2-") and e["target"].startswith("ALE-P3-") for e in g["edges"]))
        reviews,links=evidence(self.rows)
        self.assertEqual(len(reviews),18)
        self.assertEqual(len(links),68)
        self.assertTrue(all(x["current_formula_match"] for x in reviews))
        self.assertTrue(all(x["current_edge_present"] for x in links))
        self.assertTrue(all(self.byid[x["id"]]["math_review_status"]=="not_reviewed" for x in reviews))

    def test_full_export(self):
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp)
            s=run(out,self.rows)
            self.assertEqual(s["topics"],len(self.rows))
            self.assertEqual(s["formula_occurrences"],sum(len(r["formulas"]) for r in self.rows))
            self.assertEqual(s["new_evidence_edges_present"],68)
            self.assertEqual(sum(s["mapping_status"].values()),len(self.rows))
            self.assertTrue((out/"prerequisites.dot").is_file())
            self.assertEqual(len((out/"curriculum-crosswalk.jsonl").read_text(encoding="utf-8").splitlines()),len(self.rows))

if __name__=="__main__":
    unittest.main()
