"""Tests for tools/persistent_state.py (authoritative queue <-> .state snapshot bridge)."""
import importlib.util
import json
import os
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TOOL = ROOT / "tools/persistent_state.py"

SCHEMA = """
CREATE TABLE topics (
    topic TEXT PRIMARY KEY, tier INTEGER NOT NULL, priority INTEGER NOT NULL DEFAULT 0,
    state TEXT NOT NULL, rounds INTEGER NOT NULL DEFAULT 0, attempts INTEGER NOT NULL DEFAULT 0,
    worker INTEGER, max_campaign INTEGER NOT NULL DEFAULT 1, lease_owner TEXT,
    lease_until INTEGER NOT NULL DEFAULT 0, heartbeat INTEGER, next_eligible INTEGER NOT NULL DEFAULT 0,
    commit_sha TEXT, reason TEXT, evidence TEXT, issues TEXT, updated INTEGER NOT NULL);
CREATE TABLE variants (
    topic TEXT NOT NULL, slot TEXT NOT NULL, state TEXT NOT NULL DEFAULT 'pending',
    fingerprint TEXT, updated INTEGER, PRIMARY KEY (topic, slot));
CREATE TABLE ledger (
    id INTEGER PRIMARY KEY AUTOINCREMENT, ts INTEGER NOT NULL, topic TEXT, worker INTEGER,
    kind TEXT NOT NULL, detail TEXT);
CREATE TABLE meta (key TEXT PRIMARY KEY, value TEXT);
"""


def load_tool():
    spec = importlib.util.spec_from_file_location("persistent_state_under_test", TOOL)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class PersistentStateCase(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="persistent-state-test-"))
        self.state = self.tmp / "state"
        self.repair = self.tmp / "repair"
        self.repair.mkdir()
        self.db = self.repair / "queue.db"
        db = sqlite3.connect(self.db)
        db.executescript(SCHEMA)
        rows = [
            ("T1", 1, "committed", "abc123"),
            ("T2", 1, "unchanged", None),
            ("T3", 2, "partial", None),
            ("T4", 2, "blocked", None),
            ("T5", 3, "claimed", None),
        ]
        for topic, tier, state, sha in rows:
            db.execute("INSERT INTO topics(topic, tier, state, rounds, attempts, commit_sha, reason, updated)"
                       " VALUES(?,?,?,?,?,?,?,?)", (topic, tier, state, 1, 1, sha, f"why {topic}", 1700000000))
            db.execute("INSERT INTO variants(topic, slot, state) VALUES(?,?,?)", (topic, "xhs-zh-cn", state))
        db.commit()
        db.close()
        self.env = dict(os.environ, MATH_NOTES_PERSISTENT_STATE=str(self.state),
                        MATH_NOTES_REPAIR_STATE=str(self.repair))

    @staticmethod
    def head_sha():
        proc = subprocess.run(["git", "rev-parse", "HEAD"], cwd=str(ROOT),
                              capture_output=True, text=True)
        if proc.returncode != 0:
            raise unittest.SkipTest("requires a git checkout")
        return proc.stdout.strip()

    def run_tool(self, *args, expect=0):
        proc = subprocess.run([sys.executable, str(TOOL), *args], cwd=str(ROOT),
                              capture_output=True, text=True, env=self.env)
        self.assertEqual(proc.returncode, expect, proc.stderr or proc.stdout)
        return proc.stdout

    def status(self):
        return json.loads(self.run_tool("status", "--json"))

    def manifest(self):
        return json.loads((self.state / "manifest.json").read_text(encoding="utf-8"))

    def test_canonical_status_mapping(self):
        tool = load_tool()
        self.assertEqual(tool.canonical("committed"), "completed")
        self.assertEqual(tool.canonical("unchanged"), "verified_no_change")
        self.assertEqual(tool.canonical("partial"), "needs-review")
        self.assertEqual(tool.canonical("blocked"), "blocked")
        self.assertEqual(tool.canonical("error"), "failed")
        self.assertEqual(tool.canonical("claimed"), "in_progress")
        self.assertEqual(tool.canonical("ready"), "in_progress")
        self.assertEqual(tool.canonical("weird"), "pending")
        self.assertEqual(tool.TERMINAL, ("committed", "unchanged"))

    def test_snapshot_layout_and_validation(self):
        self.run_tool("snapshot")
        manifest = self.manifest()
        self.assertEqual(manifest["expected_topics"], 5)
        self.assertEqual(manifest["counts"], {"completed": 1, "verified_no_change": 1,
                                              "needs-review": 1, "blocked": 1, "in_progress": 1})
        self.assertEqual(sorted(manifest["outstanding"]), ["T3", "T4", "T5"])
        self.assertEqual(sorted(manifest["actionable"]), ["T3", "T4", "T5"])
        self.assertEqual(sorted(p.name for p in self.state.glob("task-*.json")),
                         ["task-T3.json", "task-T4.json", "task-T5.json"])
        self.assertEqual(list(self.state.glob("*.tmp")), [])
        record = json.loads((self.state / "task-T3.json").read_text(encoding="utf-8"))
        self.assertEqual(record["status"], "needs-review")
        self.assertEqual(record["tier"], 2)
        result = self.status()
        self.assertTrue(result["ok"], result["problems"])
        self.assertEqual(result["outstanding"], ["T3", "T4", "T5"])
        self.assertEqual(len(result["digest"]), 64)

    def test_missing_manifest_is_invalid(self):
        self.run_tool("snapshot")
        (self.state / "manifest.json").unlink()
        result = self.status()
        self.assertFalse(result["ok"])
        self.assertTrue(any("manifest.json missing" in p for p in result["problems"]))

    def test_corrupt_manifest_is_invalid(self):
        self.run_tool("snapshot")
        (self.state / "manifest.json").write_text("{not json", encoding="utf-8")
        result = self.status()
        self.assertFalse(result["ok"])
        self.assertTrue(any("unreadable" in p for p in result["problems"]))
        (self.state / "manifest.json").write_text(json.dumps({"schema": 99}), encoding="utf-8")
        self.assertFalse(self.status()["ok"])

    def test_missing_task_record_is_invalid(self):
        self.run_tool("snapshot")
        (self.state / "task-T4.json").unlink()
        result = self.status()
        self.assertFalse(result["ok"])
        self.assertTrue(any("task records missing" in p for p in result["problems"]))

    def test_stale_snapshot_is_invalid(self):
        self.run_tool("snapshot")
        db = sqlite3.connect(self.db)
        db.execute("UPDATE topics SET state='committed', commit_sha='def456' WHERE topic='T3'")
        db.commit()
        db.close()
        result = self.status()
        self.assertFalse(result["ok"])
        self.assertTrue(any("snapshot stale" in p or "digest mismatch" in p for p in result["problems"]))

    def test_inventory_shrink_is_invalid(self):
        self.run_tool("snapshot")
        db = sqlite3.connect(self.db)
        db.execute("DELETE FROM topics WHERE topic='T5'")
        db.commit()
        db.close()
        result = self.status()
        self.assertFalse(result["ok"])
        self.assertTrue(any("inventory size changed" in p for p in result["problems"]))

    def test_empty_queue_is_invalid(self):
        db = sqlite3.connect(self.db)
        db.execute("DELETE FROM topics")
        db.commit()
        db.close()
        (self.state).mkdir(parents=True, exist_ok=True)
        (self.state / "manifest.json").write_text(json.dumps({
            "schema": 1, "expected_topics": 5, "digest": "a" * 64, "outstanding": []}), encoding="utf-8")
        result = self.status()
        self.assertFalse(result["ok"])
        self.assertTrue(any("no task rows" in p for p in result["problems"]))

    def test_external_blocker_is_reported_not_actionable(self):
        self.run_tool("snapshot")
        out = json.loads(self.run_tool("blocker", "T4", "--cause", "needs renderer change",
                                       "--action", "owner must authorize renderer edit"))
        self.assertEqual(out["blocker_kind"], "external")
        result = self.status()
        self.assertEqual(result["actionable"], ["T3", "T5"])
        self.assertEqual(result["external_blockers"], ["T4"])
        self.assertTrue(result["ok"], result["problems"])
        record = json.loads((self.state / "task-T4.json").read_text(encoding="utf-8"))
        self.assertEqual(record["blocker"]["kind"], "external")
        self.assertEqual(record["blocker"]["required_action"], "owner must authorize renderer edit")

        # an internal blocker stays actionable
        self.run_tool("blocker", "T3", "--cause", "needs rewrite", "--action", "rewrite prose",
                      "--kind", "internal")
        result = self.status()
        self.assertIn("T3", result["actionable"])
        self.assertNotIn("T3", result["external_blockers"])

    def test_complete_updates_queue_ledger_and_snapshot(self):
        sha = self.head_sha()
        self.run_tool("snapshot")
        out = json.loads(self.run_tool("complete", "T3", "--commit", sha[:10], "--reason", "verified ok"))
        self.assertEqual(out["status"], "completed")
        self.assertEqual(out["outstanding"], 2)
        db = sqlite3.connect(self.db)
        state, stored = db.execute("SELECT state, commit_sha FROM topics WHERE topic='T3'").fetchone()
        kinds = [r[0] for r in db.execute("SELECT kind FROM ledger WHERE topic='T3'")]
        db.close()
        self.assertEqual(state, "committed")
        self.assertEqual(stored, sha[:10])
        self.assertIn("state-persistent", kinds)
        self.assertFalse((self.state / "task-T3.json").exists())
        self.assertTrue(self.status()["ok"])

    def test_reopen_clears_blocker(self):
        self.run_tool("snapshot")
        self.run_tool("blocker", "T4", "--cause", "x", "--action", "y")
        self.assertEqual(self.status()["external_blockers"], ["T4"])
        self.run_tool("reopen", "T4", "--reason", "re-checked")
        result = self.status()
        self.assertTrue(result["ok"], result["problems"])
        self.assertIn("T4", result["actionable"])
        self.assertEqual(result["external_blockers"], [])

    def test_unknown_topic_rejected(self):
        self.run_tool("snapshot")
        self.run_tool("complete", "NOPE", "--commit", self.head_sha()[:10], "--reason", "y", expect=1)

    def test_complete_rejects_unverifiable_commit(self):
        sha = self.head_sha()
        self.run_tool("snapshot")
        for bad in ("", "not-a-sha", "deadbeefdeadbeef", sha + "ff"):
            out = json.loads(self.run_tool("complete", "T3", "--commit", bad, "--reason", "x", expect=2))
            self.assertEqual(out["status"], "rejected", bad)
        db = sqlite3.connect(self.db)
        state = db.execute("SELECT state FROM topics WHERE topic='T3'").fetchone()[0]
        db.close()
        self.assertEqual(state, "partial", "rejected complete must not change the queue")
        self.assertEqual(self.status()["outstanding"], ["T3", "T4", "T5"])

    def test_wrong_type_task_records_fail_closed_and_snapshot_recovers(self):
        self.run_tool("snapshot")
        for garbage in ("null", "[]", "17"):
            (self.state / "task-T4.json").write_text(garbage, encoding="utf-8")
            result = self.status()
            self.assertFalse(result["ok"], garbage)
            self.assertTrue(any("task record" in p for p in result["problems"]), result["problems"])
        self.run_tool("snapshot")  # recovery rewrites the corrupt record
        self.assertTrue(self.status()["ok"])
        self.assertEqual(json.loads((self.state / "task-T4.json").read_text())["id"], "T4")

    def test_missing_queue_db_fails_loudly(self):
        self.db.unlink()
        self.run_tool("status", "--json", expect=1)


if __name__ == "__main__":
    unittest.main()
