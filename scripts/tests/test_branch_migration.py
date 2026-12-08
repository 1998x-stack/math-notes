"""Migration tests using isolated temporary queue state and Git repositories."""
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
                if args==("rev-parse","--show-object-format"):return b"sha1\n"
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
                if args==("rev-parse","--show-object-format"):return b"sha1\n"
                if args[0]=="rev-parse":return ((("a" if args[-1].startswith("refs/heads/") else "b")*40)+"\n").encode()
                return b""
            with patch("scripts.branch_migration._git",side_effect=git):
                result=preflight("a"*40,"b"*40,state=state)
            self.assertTrue(result["eligible_for_next_phase"])
            self.assertFalse(result["binding_changed"])
            self.assertFalse(result["production_authorized"])
            self.assertEqual(core.read(state/"git-branch.json"),old)

    def test_apply_replays_after_binding_write_and_preserves_queue(self):
        from scripts import branch_migration as m
        with tempfile.TemporaryDirectory() as d:
            state=Path(d)
            (state/"controller.lock").touch()
            original={"branch":"refs/heads/production"}
            core.atomic_json(state/"git-branch.json",original)
            conn=queue_db.connect(state/"jobs.sqlite3")
            queue_db.enqueue(conn,[{"key":"TEST","fingerprint":"a"*64}])
            conn.close()
            def git(root,*args):
                if args[0]=="symbolic-ref":return b"refs/heads/main\n"
                if args==("rev-parse","--show-object-format"):return b"sha1\n"
                if args[0]=="rev-parse":return ((("a" if args[-1].startswith("refs/heads/") else "b")*40)+"\n").encode()
                return b""
            with patch("scripts.branch_migration._git",side_effect=git):
                p=m.preflight("a"*40,"b"*40,state=state)
                original_write=m.atomic_json
                def crash(path,value):
                    original_write(path,value)
                    if path==state/"git-branch.json":raise RuntimeError("injected binding crash")
                with patch("scripts.branch_migration.atomic_json",side_effect=crash):
                    with self.assertRaisesRegex(RuntimeError,"injected binding crash"):
                        m.apply("a"*40,"b"*40,p["plan_sha"],state=state)
                self.assertTrue((state/"branch-migration-pending.json").is_file())
                self.assertEqual(core.read(state/"git-branch.json"),{"branch":"refs/heads/main"})
                with self.assertRaises(core.Blocked):
                    m.preflight("a"*40,"b"*40,state=state)
                result=m.apply("a"*40,"b"*40,p["plan_sha"],state=state)
                self.assertFalse((state/"branch-migration-pending.json").exists())
                self.assertTrue(Path(result["receipt"]).is_file())
                self.assertFalse(result["queue_mutated"])
                conn=queue_db.connect_readonly(state/"jobs.sqlite3")
                try:self.assertEqual(conn.execute("SELECT status FROM jobs").fetchone()[0],"PENDING")
                finally:conn.close()

    def test_real_git_ancestry_and_stale_plan(self):
        import subprocess
        from scripts import branch_migration as m
        with tempfile.TemporaryDirectory() as d:
            base=Path(d);root=base/"repo";root.mkdir();state=base/"state";state.mkdir()
            def git(*args):
                return subprocess.check_output(["git","-C",str(root),*args],stderr=subprocess.STDOUT).decode().strip()
            git("init","-b","main")
            git("config","user.name","Fixture")
            git("config","user.email","fixture@example.invalid")
            (root/"file").write_text("source")
            git("add","file");git("commit","-m","source");git("branch","production")
            source=git("rev-parse","HEAD")
            (root/"file").write_text("target")
            git("commit","-am","target");target=git("rev-parse","HEAD")
            (state/"controller.lock").touch()
            core.atomic_json(state/"git-branch.json",{"branch":"refs/heads/production"})
            conn=queue_db.connect(state/"jobs.sqlite3")
            queue_db.enqueue(conn,[{"key":"TEST","fingerprint":"a"*64}])
            p=m.preflight(source,target,root=root,state=state)
            queue_db.update(conn,"TEST","BLOCKED","changed")
            with self.assertRaisesRegex(core.Blocked,"stale"):
                m.apply(source,target,p["plan_sha"],root=root,state=state)
            self.assertEqual(core.read(state/"git-branch.json"),{"branch":"refs/heads/production"})
            p=m.preflight(source,target,root=root,state=state)
            result=m.apply(source,target,p["plan_sha"],root=root,state=state)
            self.assertTrue(result["binding_changed"])
            self.assertEqual(conn.execute("SELECT status FROM jobs").fetchone()[0],"BLOCKED")
            conn.close()

    def test_rollback_replays_and_rejects_changed_queue(self):
        from scripts import branch_migration as m
        with tempfile.TemporaryDirectory() as d:
            state=Path(d);(state/"controller.lock").touch()
            original={"branch":"refs/heads/production"}
            core.atomic_json(state/"git-branch.json",original)
            conn=queue_db.connect(state/"jobs.sqlite3")
            queue_db.enqueue(conn,[{"key":"TEST","fingerprint":"a"*64}])
            def git(root,*args):
                if args[0]=="symbolic-ref":return b"refs/heads/main\n"
                if args==("rev-parse","--show-object-format"):return b"sha1\n"
                if args[0]=="rev-parse":return ((("a" if args[-1].startswith("refs/heads/") else "b")*40)+"\n").encode()
                return b""
            with patch("scripts.branch_migration._git",side_effect=git):
                p=m.preflight("a"*40,"b"*40,state=state)
                applied=m.apply("a"*40,"b"*40,p["plan_sha"],state=state)
                receipt=core.sha(Path(applied["receipt"]))
                with self.assertRaises(core.Blocked):m.rollback(p["plan_sha"],"0"*64,state=state)
                with conn:
                    conn.execute("UPDATE jobs SET attempts=1")
                with self.assertRaisesRegex(core.Blocked,"evidence changed"):
                    m.rollback(p["plan_sha"],receipt,state=state)
                with conn:
                    conn.execute("UPDATE jobs SET attempts=0")
                write=m.atomic_json
                def crash(path,value):
                    write(path,value)
                    if path==state/"git-branch.json":raise RuntimeError("rollback crash")
                with patch("scripts.branch_migration.atomic_json",side_effect=crash):
                    with self.assertRaisesRegex(RuntimeError,"rollback crash"):m.rollback(p["plan_sha"],receipt,state=state)
                self.assertTrue((state/"branch-migration-pending.json").is_file())
                with self.assertRaisesRegex(core.Blocked,"pending rollback"):
                    m.apply("a"*40,"b"*40,p["plan_sha"],state=state)
                result=m.rollback(p["plan_sha"],receipt,state=state)
                self.assertTrue(result["ok"])
                self.assertEqual(core.read(state/"git-branch.json"),original)
                self.assertFalse((state/"branch-migration-pending.json").exists())
                self.assertTrue(m.rollback(p["plan_sha"],receipt,state=state)["already_rolled_back"])
                self.assertEqual(conn.execute("SELECT attempts FROM jobs").fetchone()[0],0)
            conn.close()
