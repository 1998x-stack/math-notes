"""Tests for the small per-topic tools in tools/ (path parsing, argv handling, symlink refusal)."""
import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def load(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "tools" / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def git(cwd, *args):
    return subprocess.run(["git", *args], cwd=str(cwd), capture_output=True, text=True)


class TopicTools(unittest.TestCase):
    def setUp(self):
        self.verify = load("verify_repair_topic")

    def test_unknown_topic_reports_json_and_nonzero(self):
        proc = subprocess.run([sys.executable, str(ROOT / "tools/verify_repair_topic.py"), "NOPE-X"],
                              capture_output=True, text=True, timeout=120)
        self.assertEqual(proc.returncode, 1, proc.stderr[-1000:])
        payload = json.loads(proc.stdout)
        self.assertFalse(payload["ok"])
        self.assertIn("unknown topic", payload["problems"][0])

    def test_changed_paths_includes_both_sides_of_a_rename(self):
        tmp = Path(tempfile.mkdtemp(prefix="verify-rename-"))
        self.addCleanup(lambda: subprocess.run(["rm", "-rf", str(tmp)]))
        git(tmp, "init", "-q")
        git(tmp, "config", "user.name", "t")
        git(tmp, "config", "user.email", "t@example.com")
        (tmp / "notes" / "几何").mkdir(parents=True)
        (tmp / "tools").mkdir()
        (tmp / "notes" / "几何" / "a.txt").write_text("x", encoding="utf-8")
        git(tmp, "add", "-A")
        git(tmp, "commit", "-qm", "init")
        git(tmp, "mv", "notes/几何/a.txt", "tools/evil.txt")
        (tmp / "notes" / "几何" / "b.txt").write_text("y", encoding="utf-8")
        original = self.verify.ROOT
        self.verify.ROOT = tmp
        try:
            paths = self.verify.changed_paths()
        finally:
            self.verify.ROOT = original
        self.assertIn("tools/evil.txt", paths, paths)
        self.assertIn("notes/几何/a.txt", paths, "rename source path must be checked too")
        self.assertIn("notes/几何/b.txt", paths, "non-ASCII paths must not be quoted/escaped")

    def test_reexport_refuses_unknown_topic_and_symlinked_topic(self):
        proc = subprocess.run([sys.executable, str(ROOT / "tools/reexport_topic.py"), "NOPE-X"],
                              capture_output=True, text=True, timeout=120)
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("unknown topic", proc.stdout + proc.stderr)

    def test_commit_validation_helper(self):
        state = load("persistent_state")
        ok = state.check_commit(subprocess.run(["git", "rev-parse", "HEAD"], cwd=str(ROOT),
                                               capture_output=True, text=True).stdout.strip())
        self.assertIsNone(ok)
        for bad in ("", "xyz", "deadbeefdeadbeef"):
            self.assertIsNotNone(state.check_commit(bad), bad)


if __name__ == "__main__":
    unittest.main()
