"""P0 recovery routing regressions using isolated SQLite; no production mutations."""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from scripts import core, queue_db, triage
from scripts.cli import main, parser

class TriageTests(unittest.TestCase):
    def test_legacy_categories(self):
        for text, expected in [
            ("repair budget exhausted; see checkpoint", "repair_budget"),
            ("existing unpromoted assets without matched seal", "existing_assets"),
            ("existing note without known seal", "existing_assets"),
            ("malformed model review output after bounded retries", "review_protocol"),
            ("Pi authentication/permission failure (401/403)", "auth_failure"),
            ("bilingual math reviewer blocked; see review JSON", "math_review"),
            ("completed bundle slots differ from recorded seal", "seal_mismatch"),
            ("unrelated message contains repair budget exhausted", "unknown"),
        ]:
            with self.subTest(text=text):
                self.assertEqual(triage.classify(text)[0], expected)

    def test_readonly_report_never_exports_raw_errors(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            conn = queue_db.connect(root / "q.db")
            try:
                queue_db.enqueue(conn, [{"key":"TEST", "fingerprint":"a"*64}])
                queue_db.update(conn, "TEST", "BLOCKED", "repair budget exhausted; private fixture SECRET")
                work = root / "work/TEST" / ("a"*64)
                core.atomic_json(work/"checkpoint.json", {"round":9,"previous":{"zh-CN":{},"en":{}},"feedback":{"gate":"math","private":"SECRET"}})
                with queue_db.connect_readonly(root/"q.db") as ro:
                    result = triage.report(ro, state=root)
                    self.assertEqual(result["counts"], {"repair_budget":1})
                    self.assertEqual(result["items"][0]["evidence"]["round"],9)
                    self.assertFalse(result["items"][0]["execution_authorized"])
                    self.assertNotIn("SECRET", core.canonical(result))
                    self.assertEqual(triage.report(ro, "TEST", state=root), result)
                self.assertEqual(conn.execute("SELECT status FROM jobs").fetchone()[0],"BLOCKED")
                self.assertFalse((work/"seal.json").exists())
            finally:
                conn.close()

    def test_missing_queue_inspect_does_not_create(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d)/"missing/q.db"
            original = queue_db.connect_readonly
            with patch("scripts.cli.db.connect_readonly", side_effect=lambda: original(path)):
                with self.assertRaises(core.Blocked):
                    main(["inspect","--topic","TEST"])
            self.assertFalse(path.parent.exists())

    def test_evidence_based_repair_eligibility(self):
        from scripts.tests.test_pipeline import packet
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);conn=queue_db.connect(root/"q.db");p=packet()
            queue_db.enqueue(conn,[p]);queue_db.update(conn,p["key"],"BLOCKED","repair budget exhausted")
            work=root/"work"/p["key"]/p["fingerprint"]
            core.atomic_json(work/"checkpoint.json",{"round":9,"previous":{"zh-CN":{},"en":{}},"feedback":{"gate":"math"}})
            slot=root/"slot";slot.mkdir()
            with patch("scripts.triage.guard_dest",return_value=slot):
                x=triage.report(conn,state=root,repair_rounds=8)["items"][0]
                self.assertEqual(x["eligibility"],"REPAIR_CANDIDATE_REVALIDATE_CURRENT_PACKET")
                self.assertFalse(x["execution_authorized"])
                (slot/"note.html").write_text("protected")
                x=triage.report(conn,state=root,repair_rounds=8)["items"][0]
                self.assertEqual(x["eligibility"],"PROTECT_ASSETS")
            conn.close()

    def test_cli_requires_scope(self):
        self.assertTrue(parser().parse_args(["triage","--all"]).all)

if __name__ == "__main__":
    unittest.main()
