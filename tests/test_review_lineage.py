import tempfile
import unittest
from pathlib import Path

from tools.repair.lineage import FILES, assets, bind, lineage, recorded
from tools.repair.transaction import git


class ReviewLineage(unittest.TestCase):
    def test_repair_uses_one_real_commit(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            stage = root / "notes/A"
            folder = stage / "en/wechat"
            (folder / "png").mkdir(parents=True)
            for file in FILES.values():
                (folder / file).write_text("old " + file)
            review = folder / "review.md"
            old = assets(folder)
            original = "".join(f"- {k} SHA-256: {v}\n" for k, v in old.items())
            review.write_text(original)
            git(root, "init", "-q")
            git(root, "add", "notes")
            git(
                root,
                "-c",
                "user.name=Test",
                "-c",
                "user.email=test@example.invalid",
                "-c",
                "commit.gpgsign=false",
                "commit",
                "-qm",
                "original",
            )
            base = git(root, "rev-parse", "HEAD")
            self.assertEqual(lineage(root, "notes/A", stage, base), {})
            (folder / "content.json").write_text("new")
            history = lineage(root, "notes/A", stage, base)
            self.assertEqual(history["en/wechat"]["historical_commit"], base)
            self.assertEqual(bind(stage, history, "test"), ["en/wechat/review.md"])
            self.assertTrue(review.read_text().startswith(original))
            self.assertEqual(recorded(review.read_text()), assets(folder))
            self.assertFalse(bind(stage, history, "test"))
            review.write_text(original.replace(old["HTML"], "a" * 64))
            with self.assertRaisesRegex(ValueError, "unresolved historical"):
                lineage(root, "notes/A", stage, base)

    def test_unsupported(self):
        self.assertEqual(recorded("No hash claim"), {})
        for text in (
            "- HTML SHA-256: abc",
            "## Snowball asset binding",
            "- Content SHA-256: " + "a" * 64,
        ):
            with self.assertRaises(ValueError):
                recorded(text)
