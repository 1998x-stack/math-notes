"""Offline regressions for parity, diagnosis, paired patch, convergence."""
import json,tempfile,unittest
from copy import deepcopy
from pathlib import Path
from unittest.mock import patch
from scripts import core
from scripts.bundle import prose_signature,numeric_tokens,resolve_generation
from scripts.diagnostics import diagnose
from scripts.convergence import record_failure
from scripts.tests.test_pipeline import sample,packet

class P0Tests(unittest.TestCase):
    def test_role_aware_comparison(self):
        self.assertEqual(prose_signature("15 是 5 的 3 倍。"),prose_signature("15 is 3 times as many as 5."))
        self.assertNotEqual(prose_signature("15 是 5 的 3 倍。"),prose_signature("15 is 5 times as many as 3."))
        self.assertEqual(numeric_tokens("5-minute interval"),numeric_tokens("5 分钟"))
        self.assertNotEqual(numeric_tokens("5-x"),numeric_tokens("5x"))
        self.assertNotEqual(numeric_tokens("−2"),numeric_tokens("2"))
    def test_collect_both_languages_even_with_parity_error(self):
        b=sample();b["en"]["theme"]="academic"
        calls=[]
        def fake(cmd,timeout):
            calls.append(cmd)
            return json.dumps({"status":"PASS","errors":[],"pages":[]})
        with tempfile.TemporaryDirectory() as d,patch("scripts.workflow.run_tool",side_effect=fake):
            result=diagnose(b,packet(),Path(d),{"render_timeout":10,"diagnostic_browser":False})
        self.assertEqual(len(calls),2)
        self.assertEqual(result["gate"],"render_or_consistency")
        self.assertEqual({c["edition"] for c in result["diagnostics"]["checks"] if c["gate"]=="communication"},{"zh-CN","en"})
    def test_split_preserves_old_bundle(self):
        b=sample();before=deepcopy(b)
        for lang in b:
            b[lang]["cards"][0]["blocks"].append(deepcopy(b[lang]["cards"][0]["blocks"][0]))
        new={}
        for lang in b:
            first,second=deepcopy(b[lang]["cards"][0]),deepcopy(b[lang]["cards"][0])
            first["blocks"]=first["blocks"][:1];second["blocks"]=second["blocks"][1:]
            second.pop("formula")
            new[lang]=[first,second]
        op={"semantic_patch":{"base_hash":core.digest(b),"operations":[{"op":"split_card","index":0,"cards":new}]}}
        result=resolve_generation(op,b,{"gate":"render"})
        self.assertEqual(len(result["en"]["cards"]),2)
        self.assertEqual(len(b["en"]["cards"]),1)
        new["en"][1]["blocks"]=[]
        with self.assertRaises(ValueError):resolve_generation(op,b,{"gate":"render"})
    def test_repeat_detection_and_best_snapshot(self):
        b=sample();feedback={"gate":"math","review":{"issues":[{"severity":"P1","page":1,"message":"fix"}]}}
        with tempfile.TemporaryDirectory() as d:
            work=Path(d)
            self.assertFalse(record_failure(work,b,feedback,0)["repeated_candidate"])
            self.assertTrue(record_failure(work,b,feedback,1)["repeated_candidate"])
            self.assertEqual(core.read(work/"best-candidate.json"),b)
            self.assertEqual(len(list((work/"candidate-history"/"initial").glob("*.json"))),2)
            self.assertFalse(record_failure(work,b,feedback,0,"a"*32)["repeated_candidate"])

if __name__=="__main__":unittest.main()
