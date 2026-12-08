"""Crash-safe refresh and non-PASS diagnostic regressions."""
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from scripts import core, queue_db, sync
from scripts.diagnostics import diagnose
from scripts.convergence import record_failure
from scripts.tests.test_pipeline import sample, packet

class SafetyTests(unittest.TestCase):
    def test_sync_crash_keeps_old_work_and_queue(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            conn=queue_db.connect(root/"q.db")
            old=packet()
            new={**old,"source_hash":"new"}
            new.pop("fingerprint")
            new["fingerprint"]=core.digest(new)
            queue_db.enqueue(conn,[old])
            work=root/"work"/old["key"]/old["fingerprint"]
            core.atomic_json(work/"checkpoint.json",{"round":1})
            slots=root/"slots"; slots.mkdir()
            try:
                with patch("scripts.sync.STATE",root),patch("scripts.sync._slots",return_value=(True,[],"")):
                    conn.execute("CREATE TRIGGER crash_update BEFORE UPDATE ON jobs BEGIN SELECT RAISE(ABORT,'injected failure'); END;")
                    with self.assertRaisesRegex(Exception,"injected failure"):
                        sync.reconcile(conn,[new],refresh=True)
                    self.assertEqual(conn.execute("SELECT fingerprint FROM jobs").fetchone()[0],old["fingerprint"])
                    self.assertEqual(core.read(work/"checkpoint.json"),{"round":1})
                    conn.execute("DROP TRIGGER crash_update")
                    sync.reconcile(conn,[new],refresh=True)
                    self.assertEqual(conn.execute("SELECT fingerprint FROM jobs").fetchone()[0],new["fingerprint"])
                    self.assertTrue((work/"checkpoint.json").is_file())
            finally:
                conn.close()

    def test_communication_nonpass_without_errors_is_not_pass(self):
        with tempfile.TemporaryDirectory() as d,patch("scripts.workflow.run_tool",return_value=json.dumps({"status":"FAIL","errors":[]})):
            got=diagnose(sample(),packet(),Path(d),{"render_timeout":10,"diagnostic_browser":False})
            self.assertEqual(got["gate"],"communication")
            self.assertEqual(len(got["diagnostics"]["issues"]),2)

    def test_editorial_skip_is_explicit_but_student_feed_skip_is_not(self):
        result=json.dumps({"status":"SKIP","mode":"editorial","errors":[]})
        with tempfile.TemporaryDirectory() as d,patch("scripts.workflow.run_tool",return_value=result):
            self.assertIsNone(diagnose(sample(),packet(),Path(d),{"render_timeout":10,"diagnostic_browser":False}))
            b=sample()
            for lang in b:b[lang]["mode"]="student-feed"
            p=packet();p["routing"]["mode"]="student-feed"
            got=diagnose(b,p,Path(d),{"render_timeout":10,"diagnostic_browser":False})
            self.assertEqual(got["gate"],"communication")

    def test_typed_issue_identity_excludes_measured_message(self):
        with tempfile.TemporaryDirectory() as d:
            work=Path(d)
            def feedback(msg):
                return {"gate":"schema","diagnostics":{"issues":[{"gate":"schema","code":"SCHEMA_maxLength","edition":"en","path":["cards",0,"title"],"message":msg}]}}
            a=record_failure(work,{"candidate":1},feedback("length 40"),0)
            b=record_failure(work,{"candidate":2},feedback("length 39"),1)
            self.assertEqual(a["introduced"],b["persistent"])
            self.assertEqual(b["introduced"],[])
            self.assertEqual(b["resolved"],[])

    def test_improving_measured_issue_does_not_trigger_plateau(self):
        with tempfile.TemporaryDirectory() as d:
            work=Path(d)
            for i,px in enumerate((24,16,8)):
                feedback={"gate":"render","diagnostics":{"issues":[{"gate":"layout","edition":"en","page":1,"element":"div:0/p:1","code":"LAYOUT_HORIZONTAL_OVERFLOW","message":"horizontal overflow: P","metric":"overflow_px","excess_px":px}]}}
                result=record_failure(work,{"candidate":i},feedback,i)
            self.assertFalse(result["stagnant_issues"])
            self.assertEqual(result["best_round"],2)
            self.assertEqual(len(result["measured_improved"]),1)
            for i in range(3,6):
                result=record_failure(work,{"candidate":i},feedback,i)
            self.assertTrue(result["stagnant_issues"])

    def test_typed_layout_diagnostic_preserves_distinct_elements(self):
        result={"status":"FAIL","errors":[],"pages":[{"page":1,"errors":["horizontal overflow: P"]}],"typed_issues":[
            {"page":1,"code":"LAYOUT_HORIZONTAL_OVERFLOW","element":f"div:{i}/p:0","metric":"overflow_px","measured":8,"allowed":3,"excess_px":5,"message":"horizontal overflow: P"} for i in range(2)]}
        def fake(cmd,timeout):
            return json.dumps(result if "diagnostic_browser.py" in cmd[1] else {"status":"PASS","errors":[]})
        with tempfile.TemporaryDirectory() as d,patch("scripts.workflow.run_tool",side_effect=fake):
            got=diagnose(sample(),packet(),Path(d),{"render_timeout":10,"diagnostic_browser":True})
            issues=got["diagnostics"]["issues"]
            self.assertEqual(len(issues),4)
            self.assertEqual(len({x["element"] for x in issues}),2)
