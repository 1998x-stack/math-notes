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
