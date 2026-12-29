"""Runs the Node test suite and a bridge<->extension contract check for state-persistent."""
import json
import shutil
import sqlite3
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NODE_TEST = ROOT / "tests/state_persistent_extension.test.mjs"
EXTENSION = ROOT / ".pi/extensions/state-persistent.ts"
STATUS_TOOL = ROOT / "tools/persistent_state.py"

PARSE_JS = """
const m = await import(process.argv[2]);
const parsed = m.parseStatus(require('node:fs').readFileSync(process.argv[3], 'utf-8'));
console.log(JSON.stringify({ok: parsed.ok, expected: parsed.expected_topics, outstanding: parsed.outstanding,
  actionable: parsed.actionable, external: parsed.external_blockers, counts: parsed.counts}));
"""


@unittest.skipUnless(shutil.which("node"), "requires node")
class StatePersistentExtension(unittest.TestCase):
    def test_extension_source_exists(self):
        self.assertTrue(EXTENSION.exists(), f"missing {EXTENSION}")

    def test_node_extension_suite(self):
        proc = subprocess.run(["node", "--test", str(NODE_TEST)], cwd=str(ROOT),
                              capture_output=True, text=True, timeout=300)
        self.assertEqual(proc.returncode, 0, proc.stdout[-4000:] + proc.stderr[-4000:])
        self.assertIn("# fail 0", proc.stdout.replace("ℹ fail 0", "# fail 0"))

    def test_bridge_status_output_parses_in_extension(self):
        """Contract: the Python bridge's `status --json` must satisfy the TS parseStatus validator."""
        tmp = Path(tempfile.mkdtemp(prefix="state-contract-"))
        try:
            repair, state = tmp / "repair", tmp / "state"
            repair.mkdir()
            db = sqlite3.connect(repair / "queue.db")
            db.executescript(
                "CREATE TABLE topics(topic TEXT PRIMARY KEY, tier INTEGER, state TEXT, rounds INTEGER DEFAULT 0,"
                " attempts INTEGER DEFAULT 0, commit_sha TEXT, reason TEXT, updated INTEGER);"
                "CREATE TABLE variants(topic TEXT, slot TEXT, state TEXT, updated INTEGER);"
                "CREATE TABLE ledger(id INTEGER PRIMARY KEY, ts INTEGER, topic TEXT, worker INTEGER, kind TEXT, detail TEXT);"
                "CREATE TABLE meta(key TEXT PRIMARY KEY, value TEXT);")
            for tid, st in (("T1", "committed"), ("T2", "partial"), ("T3", "blocked")):
                db.execute("INSERT INTO topics(topic,tier,state,updated) VALUES(?,?,?,?)", (tid, 1, st, 1))
            db.commit()
            db.close()
            env = {"MATH_NOTES_PERSISTENT_STATE": str(state), "MATH_NOTES_REPAIR_STATE": str(repair),
                   "PATH": "/usr/bin:/bin:/opt/homebrew/bin"}
            subprocess.run([shutil.which("python3") or "python3", str(STATUS_TOOL), "snapshot"],
                           cwd=str(ROOT), env=env, check=True, capture_output=True, text=True)
            raw = subprocess.run([shutil.which("python3") or "python3", str(STATUS_TOOL), "status", "--json"],
                                 cwd=str(ROOT), env=env, check=True, capture_output=True, text=True).stdout
            (tmp / "status.json").write_text(raw, encoding="utf-8")
            parsed = subprocess.run(
                ["node", "--input-type=module", "-e",
                 f"import {{ createRequire }} from 'node:module'; const require = createRequire(import.meta.url);"
                 f"const {{ parseStatus }} = await import({json.dumps(EXTENSION.as_uri())});"
                 f"const fs = require('node:fs');"
                 f"const s = parseStatus(fs.readFileSync({json.dumps(str(tmp / 'status.json'))}, 'utf-8'));"
                 f"console.log(JSON.stringify({{ok: s.ok, expected: s.expected_topics, outstanding: s.outstanding,"
                 f" actionable: s.actionable, external: s.external_blockers, counts: s.counts}}));"],
                cwd=str(ROOT), capture_output=True, text=True, timeout=60)
            self.assertEqual(parsed.returncode, 0, parsed.stderr[-2000:])
            out = json.loads(parsed.stdout)
            self.assertTrue(out["ok"])
            self.assertEqual(out["expected"], 3)
            self.assertEqual(out["outstanding"], ["T2", "T3"])
            self.assertEqual(out["actionable"], ["T2", "T3"])
            self.assertEqual(out["external"], [])
            self.assertEqual(out["counts"], {"completed": 1, "needs-review": 1, "blocked": 1})
        finally:
            shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    unittest.main()
