import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
TEXT=(ROOT/".github/workflows/recover-primary-topics.yml").read_text(encoding="utf-8")


class RecoveryWorkflowTests(unittest.TestCase):
    def test_write_recovery_is_manual_and_pinned_to_trusted_ref(self):
        self.assertIn("workflow_dispatch:",TEXT)
        self.assertNotIn("pull_request",TEXT)
        self.assertIn("github.ref == 'refs/heads/fix/recover-two-primary-topics'",TEXT)
        self.assertIn('test "$(git rev-parse HEAD)" = "${{ github.sha }}"',TEXT)

    def test_noop_recovery_is_successful(self):
        self.assertIn('echo "No generated changes to commit."',TEXT)
        self.assertNotIn("exit 1",TEXT)


if __name__=="__main__":unittest.main()
