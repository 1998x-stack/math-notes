"""Explicit restart fault injection; no real notes, Git, or Pi calls."""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from scripts import core, queue_db, recovery_journal as j
from scripts.tests.test_pipeline import packet

class RestartTests(unittest.TestCase):
    def test_restart_replays_after_move_before_database_commit(self):
        with tempfile.TemporaryDirectory() as d:
            state=Path(d); p=packet(); conn=queue_db.connect(state/"q.db")
            queue_db.enqueue(conn,[p]); queue_db.update(conn,p["key"],"BLOCKED","repair budget exhausted")
            work=state/"work"/p["key"]/p["fingerprint"]
            core.atomic_json(work/"checkpoint.json",{"round":9,"fixture":"preserved"})
            slot=state/"slot";slot.mkdir()
            row=dict(conn.execute("SELECT * FROM jobs").fetchone())
            with patch("scripts.recovery_journal.guard_dest",return_value=slot):
                conn.execute("CREATE TRIGGER crash_update BEFORE UPDATE ON jobs BEGIN SELECT RAISE(ABORT,'injected failure'); END;")
                with self.assertRaisesRegex(Exception,"injected failure"):
                    j.begin_restart(conn,state,row)
                self.assertFalse(work.exists())
                self.assertEqual(conn.execute("SELECT status FROM jobs").fetchone()[0],"BLOCKED")
                intent=j.pending(state,p["key"])
                self.assertEqual(intent["kind"],"restart")
                conn.execute("DROP TRIGGER crash_update")
                result=j.replay_all(conn,state)[0]
                self.assertEqual(conn.execute("SELECT status FROM jobs").fetchone()[0],"PENDING")
                self.assertEqual(core.read(Path(result["archive"])/"work/checkpoint.json"),{"round":9,"fixture":"preserved"})
                self.assertIsNone(j.pending(state,p["key"]))
            conn.close()

    def test_seal_protected_even_when_slots_empty(self):
        with tempfile.TemporaryDirectory() as d:
            state=Path(d); p=packet(); conn=queue_db.connect(state/"q.db")
            queue_db.enqueue(conn,[p]);queue_db.update(conn,p["key"],"BLOCKED","fixture")
            work=state/"work"/p["key"]/p["fingerprint"]
            core.atomic_json(work/"seal.json",{})
            slot=state/"slot";slot.mkdir()
            with patch("scripts.recovery_journal.guard_dest",return_value=slot),self.assertRaisesRegex(core.Blocked,"sealed work"):
                j.begin_restart(conn,state,dict(conn.execute("SELECT * FROM jobs").fetchone()))
            self.assertTrue((work/"seal.json").is_file())
            self.assertIsNone(j.pending(state,p["key"]))
            conn.close()
