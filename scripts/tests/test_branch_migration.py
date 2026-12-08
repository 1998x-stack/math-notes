"""Read-only migration guard fixtures; no actual checkout or local queue changes."""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from scripts import core, queue_db
from scripts.branch_migration import preflight

class MigrationTests(unittest.TestCase):
    def test_missing_state_not_created(self):
        with tempfile.TemporaryDirectory() as d:
            state=Path(d)/"missing"
            with self.assertRaises(core.Blocked):
                preflight("a"*40,"b"*40,state=state)
            self.assertFalse(state.exists())
    def test_pending_transaction_refuses_and_binding_unchanged(self):
        with tempfile.TemporaryDirectory() as d:
            state=Path(d)
            (state/"controller.lock").touch()
            old={"branch":"refs/heads/production"}
            core.atomic_json(state/"git-branch.json",old)
            core.atomic_json(state/"git-pending.json",{})
            def git(root,*args):
                if args[0]=="symbolic-ref":return b"refs/heads/main\n"
                if args[0]=="rev-parse":return ((("a" if args[-1].startswith("refs/heads/") else "b")*40)+"\n").encode()
                return b""
            with patch("scripts.branch_migration._git",side_effect=git):
                with self.assertRaisesRegex(core.Blocked,"pending Git transaction"):
                    preflight("a"*40,"b"*40,state=state)
            self.assertEqual(core.read(state/"git-branch.json"),old)
            self.assertTrue((state/"git-pending.json").exists())
    def test_empty_stopped_queue_preflight_is_readonly(self):
        with tempfile.TemporaryDirectory() as d:
            state=Path(d)
            (state/"controller.lock").touch()
            old={"branch":"refs/heads/production"}
            core.atomic_json(state/"git-branch.json",old)
            conn=queue_db.connect(state/"jobs.sqlite3");conn.close()
            def git(root,*args):
                if args[0]=="symbolic-ref":return b"refs/heads/main\n"
                if args[0]=="rev-parse":return ((("a" if args[-1].startswith("refs/heads/") else "b")*40)+"\n").encode()
                return b""
            with patch("scripts.branch_migration._git",side_effect=git):
                result=preflight("a"*40,"b"*40,state=state)
            self.assertTrue(result["eligible_for_next_phase"])
            self.assertFalse(result["binding_changed"])
            self.assertFalse(result["production_authorized"])
            self.assertEqual(core.read(state/"git-branch.json"),old)
