"""Administrative stop and heartbeat regressions; no live Pi or production state."""
import tempfile
import sqlite3
import threading
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, patch

from scripts import core, progress, queue_db, usage
from scripts.cli import RunState, worker
from scripts.pi_runtime import Pi
from scripts.tests.test_pipeline import sample, packet
from scripts.workflow import execute


class ShutdownTests(unittest.TestCase):
    def test_finished_call_is_journalled_before_next_call_is_stopped(self):
        stop=threading.Event()
        pi=Pi.__new__(Pi)
        pi.stop_event=stop
        pi.c={"model":"fixture/model","thinking":"high"}
        pi.journal=Mock()
        def response(*args):
            stop.set()
            return {"ok":True,"answer":2},{"input":1}
        pi._call=Mock(side_effect=response)
        payload={"task":{"topic_id":"TEST","fingerprint":"a"*64}}
        with patch("scripts.pi_runtime.usage.record") as usage:
            self.assertEqual(pi.call("probe",payload,Path("unused")),{"ok":True,"answer":2})
            with self.assertRaises(core.RunInterrupted):pi.call("probe",payload,Path("unused"))
        pi._call.assert_called_once()
        usage.assert_called_once()
        pi.journal.record.assert_called_once()
        self.assertEqual(pi.journal.record.call_args.args[0]["outcome"],"completed")

    def test_stop_preserves_candidate_and_math_cache_for_resume(self):
        for stop_role in ("generate","review_math"):
            with self.subTest(role=stop_role),tempfile.TemporaryDirectory() as d:
                root=Path(d);p=packet();stop=threading.Event();roles=[]
                slots={e["variant"]:root/e["variant"] for e in p["editions"]}
                for slot in slots.values():slot.mkdir()
                def call(role,*args):
                    roles.append(role)
                    if role==stop_role:stop.set()
                    return sample() if role=="generate" else {
                        "verdict":"blocked","issues":[],"evidence":["fixture unresolved claim"]}
                pi=SimpleNamespace(identity={"fixture":True},stop_event=stop,call=call)
                conn=queue_db.connect(root/"q.db");queue_db.enqueue(conn,[p])
                try:
                    with patch("scripts.workflow.STATE",root/"state"),patch(
                        "scripts.workflow.guard_dest",side_effect=lambda e:slots[e["variant"]]),patch(
                        "scripts.diagnostics.diagnose",return_value=None),patch("scripts.workflow.render_cached") as render:
                        with self.assertRaises(core.RunInterrupted):execute(conn,p,core.config(),pi)
                        work=root/"state/work"/p["key"]/p["fingerprint"]
                        cp=core.read(work/"checkpoint.json")
                        self.assertEqual(cp["candidate"],sample())
                        self.assertEqual(cp["round"],0)
                        self.assertFalse((work/"seal.json").exists())
                        stop.clear()
                        with self.assertRaises(core.Blocked):execute(conn,p,core.config(),pi)
                        self.assertEqual(roles,["generate","review_math"])
                        render.assert_not_called()
                        self.assertTrue(all(not list(slot.iterdir()) for slot in slots.values()))
                finally:conn.close()

    def test_worker_returns_interrupted_claim_without_spending_retry(self):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/"q.db";conn=queue_db.connect(path)
            queue_db.enqueue(conn,[{"key":"TEST","fingerprint":"a"*64}])
            conn.execute("UPDATE jobs SET attempts=2");conn.commit()
            stop=threading.Event();run=Mock()
            connect=queue_db.connect
            def interrupt(*args):
                stop.set();raise core.RunInterrupted()
            with patch("scripts.cli.db.connect",side_effect=lambda:connect(path)),patch(
                "scripts.cli.execute",side_effect=interrupt):
                worker({"TEST"},core.config(),None,stop,run)
            row=conn.execute("SELECT * FROM jobs").fetchone()
            self.assertEqual((row["status"],row["attempts"]),("PENDING",2))
            run.set_fatal.assert_not_called();conn.close()

    def test_stop_request_is_visible_while_current_call_drains(self):
        with tempfile.TemporaryDirectory() as d:
            conn=queue_db.connect(Path(d)/"q.db");stop=threading.Event()
            run=RunState([],stop_event=stop);stop.set()
            with patch("scripts.progress.STATE",Path(d)),patch("scripts.progress.usage.summary",return_value={}):
                run.update(conn)
                self.assertTrue(core.read(Path(d)/"progress.json")["stop_requested"])
            conn.close()


class HeartbeatTests(unittest.TestCase):
    def test_monitoring_connection_is_readonly_and_never_creates_queue(self):
        with tempfile.TemporaryDirectory() as d:
            missing=Path(d)/"missing"/"queue.db"
            with self.assertRaises(core.Blocked):queue_db.connect_readonly(missing)
            self.assertFalse(missing.parent.exists())
            path=Path(d)/"queue.db";writer=queue_db.connect(path)
            queue_db.enqueue(writer,[{"key":"TEST","fingerprint":"a"*64}])
            reader=queue_db.connect_readonly(path)
            try:
                self.assertEqual(reader.execute("SELECT COUNT(*) FROM jobs").fetchone()[0],1)
                with self.assertRaises(sqlite3.OperationalError):reader.execute("DELETE FROM jobs")
            finally:reader.close();writer.close()

    def test_run_usage_excludes_earlier_calls_for_same_topic(self):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/"usage.jsonl"
            with patch("scripts.usage.time.time",return_value=10):
                usage.record(key="TEST",role="generate",outcome="completed",call_id="old",usage={"input":3},path=path)
            with patch("scripts.usage.time.time",return_value=20):
                usage.record(key="TEST",role="review_math",outcome="completed",call_id="current",usage={"input":7},path=path)
            self.assertEqual(usage.summary({"TEST"},path)["calls"],2)
            recent=usage.summary({"TEST"},path,since=15)
            self.assertEqual(recent["calls"],1)
            self.assertEqual(recent["usage"],{"input":7})

    def test_frozen_queue_does_not_make_old_heartbeat_fresh(self):
        with tempfile.TemporaryDirectory() as d:
            conn=queue_db.connect(Path(d)/"q.db")
            queue_db.enqueue(conn,[{"key":"TEST","fingerprint":"a"*64}])
            with patch("scripts.progress.usage.summary",return_value={}):
                saved=progress.snapshot(conn,["TEST"])
                self.assertFalse(progress.status_view(conn,saved)["stale"])
                saved["updated_at"]=(datetime.now(timezone.utc)-timedelta(minutes=5)).isoformat()
                view=progress.status_view(conn,saved)
                self.assertTrue(view["stale"])
                self.assertEqual(view["heartbeat"]["status"],"STALE")
                self.assertIsNotNone(view["live"])
                saved["finished"]=True
                self.assertFalse(progress.status_view(conn,saved)["stale"])
                self.assertEqual(progress.heartbeat(saved)["status"],"FINISHED")
            conn.close()

    def test_invalid_clock_evidence_is_explicit(self):
        self.assertEqual(progress.heartbeat({"updated_at":"bad"})["status"],"UNKNOWN")
        self.assertEqual(progress.heartbeat({"updated_at":"2026-12-04T08:00:00"})["status"],"UNKNOWN")
        future=(datetime.now(timezone.utc)+timedelta(minutes=5)).isoformat()
        self.assertEqual(progress.heartbeat({"updated_at":future})["status"],"STALE")
