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

    def test_restart_replays_after_receipt_write(self):
        with tempfile.TemporaryDirectory() as d:
            state=Path(d);p=packet();conn=queue_db.connect(state/"q.db")
            queue_db.enqueue(conn,[p]);queue_db.update(conn,p["key"],"BLOCKED","fixture")
            work=state/"work"/p["key"]/p["fingerprint"]
            core.atomic_json(work/"checkpoint.json",{"round":4})
            slot=state/"slot";slot.mkdir()
            row=dict(conn.execute("SELECT * FROM jobs").fetchone())
            write=j.atomic_json
            def crash(path,value):
                write(path,value)
                if path.name=="receipt.json":raise RuntimeError("after receipt")
            with patch("scripts.recovery_journal.guard_dest",return_value=slot):
                with patch("scripts.recovery_journal.atomic_json",side_effect=crash):
                    with self.assertRaisesRegex(RuntimeError,"after receipt"):j.begin_restart(conn,state,row)
                self.assertEqual(conn.execute("SELECT status FROM jobs").fetchone()[0],"PENDING")
                self.assertIsNotNone(j.pending(state,p["key"]))
                result=j.replay_all(conn,state)[0]
                self.assertEqual(core.read(Path(result["archive"])/"work/checkpoint.json"),{"round":4})
                self.assertIsNone(j.pending(state,p["key"]))
            conn.close()

    def test_restart_refuses_changed_archive_after_crash(self):
        with tempfile.TemporaryDirectory() as d:
            state=Path(d);p=packet();conn=queue_db.connect(state/"q.db")
            queue_db.enqueue(conn,[p]);queue_db.update(conn,p["key"],"BLOCKED","fixture")
            work=state/"work"/p["key"]/p["fingerprint"]
            core.atomic_json(work/"checkpoint.json",{"round":4})
            slot=state/"slot";slot.mkdir()
            row=dict(conn.execute("SELECT * FROM jobs").fetchone())
            with patch("scripts.recovery_journal.guard_dest",return_value=slot):
                conn.execute("CREATE TRIGGER crash_update BEFORE UPDATE ON jobs BEGIN SELECT RAISE(ABORT,'injected failure'); END;")
                with self.assertRaisesRegex(Exception,"injected failure"):j.begin_restart(conn,state,row)
                conn.execute("DROP TRIGGER crash_update")
                tx=j.pending(state,p["key"])
                archive=state/"archive"/"recovery"/("restart-"+p["key"]+"-"+tx["archive_id"])/"work"
                core.atomic_json(archive/"checkpoint.json",{"round":0})
                with self.assertRaisesRegex(core.Blocked,"changed"):j.replay_all(conn,state)
                self.assertIsNotNone(j.pending(state,p["key"]))
                self.assertEqual(conn.execute("SELECT status FROM jobs").fetchone()[0],"BLOCKED")
            conn.close()

    def test_controller_rejects_wrong_branch_before_mutation(self):
        from scripts.cli import controller_lock
        with tempfile.TemporaryDirectory() as d:
            state=Path(d)
            core.atomic_json(state/"git-branch.json",{"branch":"refs/heads/production"})
            with patch("scripts.cli.STATE",state),patch("scripts.branch_migration._git",return_value=b"refs/heads/main\n"):
                with self.assertRaisesRegex(core.Blocked,"another branch"):
                    with controller_lock():self.fail("mutation reached")
