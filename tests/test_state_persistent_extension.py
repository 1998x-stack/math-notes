"""Runs the Node test suite for .pi/extensions/state-persistent.ts from Python unittest."""
import shutil
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NODE_TEST = ROOT / "tests/state_persistent_extension.test.mjs"
EXTENSION = ROOT / ".pi/extensions/state-persistent.ts"


@unittest.skipUnless(shutil.which("node"), "requires node")
class StatePersistentExtension(unittest.TestCase):
    def test_extension_source_exists(self):
        self.assertTrue(EXTENSION.exists(), f"missing {EXTENSION}")

    def test_node_extension_suite(self):
        proc = subprocess.run(["node", "--test", str(NODE_TEST)], cwd=str(ROOT),
                              capture_output=True, text=True, timeout=300)
        self.assertEqual(proc.returncode, 0, proc.stdout[-4000:] + proc.stderr[-4000:])
        self.assertIn("# fail 0", proc.stdout.replace("ℹ fail 0", "# fail 0"))


if __name__ == "__main__":
    unittest.main()
