"""Exercise the real Git, SQLite and filesystem boundary in disposable repositories."""

import json
import os
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from tools import repair_queue
from tools.repair.journal import Journal, PHASES, migrate
from tools.repair.transaction import Operation, git

FILE = "zh-CN/wechat/content.json"


def seed(root):
    j = Journal(root / "queue", root / ".state/snowball")
    return j


def run(root, point="", evaluator=None):
    def crash(name):
        if name == point:
            os._exit(72)

    def evaluate(stage, d):
        (stage / FILE).write_text("partial")
        crash("EXPORT")
        (stage / FILE).write_text("new")
        return {
            "audit": {"outcome": "repair", "math": "fixture", "findings": []},
            "review": {
                "verdict": "pass",
                "independent": "fixture",
                "visual": "fixture",
                "strength": "test",
            },
            "gates": {"ok": True},
        }

    with seed(root) as j:
        j.seed(["A", "B"], "work", git(root, "rev-parse", "HEAD"), 2)
        if not list(j.receipts()):
            Operation(
                j, root, "notes/A", lambda: {"rule": 1}, evaluator or evaluate, crash
            ).run("A")
        return j.snapshot()


class Recovery(unittest.TestCase):
    def sandbox(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name).resolve()
        git(root, "init", "-q", "-b", "work")
        git(root, "config", "user.name", "Fixture")
        git(root, "config", "user.email", "fixture@example.invalid")
        git(root, "config", "commit.gpgsign", "false")
        p = root / "notes/A" / FILE
        p.parent.mkdir(parents=True)
        p.write_text("old")
        (p.parent / "publication.json").write_text("reviewing")
        (root / "user").write_text("unrelated")
        git(root, "add", ".")
        git(root, "commit", "-qm", "initial")
        (root / "user").write_text("untouched")
        git(root, "add", "user")
        repair_queue.connect(root / "queue").close()
        return root

    def crash(self, root, point):
        code = "import sys;sys.path.insert(0,'tests');from test_snowball import run,Path;run(Path(sys.argv[1]),sys.argv[2])"
        p = subprocess.run(
            [sys.executable, "-c", code, str(root), point],
            cwd=Path(__file__).resolve().parents[1],
        )
        self.assertEqual(p.returncode, 72)

    def test_stale_render_detection(self):
        from unittest.mock import patch
        from tools.repair import evaluate

        root = self.sandbox()
        stage = root / "stage"
        for slot in ("en/wechat", "zh-CN/wechat"):
            folder = stage / slot
            folder.mkdir(parents=True)
            (folder / "content.json").write_text('{"cards":[]}')
            (folder / "note.html").write_text("old")
        with patch.object(evaluate, "build", return_value="new"):
            self.assertEqual(
                evaluate.stale_renders(stage), ["en/wechat", "zh-CN/wechat"]
            )
        with patch.object(evaluate, "build", return_value="old"):
            self.assertEqual(evaluate.stale_renders(stage), [])

    def test_empty_response_is_retried_once(self):
        from unittest.mock import patch
        from tools.repair import evaluate

        calls = []

        def fake(*args, **kwargs):
            calls.append(args)
            if len(calls) == 1:
                raise ConnectionError("review-image empty response exit 0 stderr=")
            return {"ok": True}

        with patch.object(evaluate, "invoke", side_effect=fake):
            self.assertEqual(
                evaluate.invoke_reply(None, "p", [], None, "op", "review"),
                {"ok": True},
            )
        self.assertEqual(len(calls), 2)

    def test_split_visual_batches_for_image_limit(self):
        from unittest.mock import patch
        from tools.repair import evaluate

        root = self.sandbox()
        area = root / "area"
        area.mkdir()
        calls = []
        counter = {"n": 0}

        def fake_invoke(
            area_, prompt, images, journal, op, role, timeout=1500,
            tools=evaluate.READ_ONLY_TOOLS, sqlite_heartbeat=True,
        ):
            calls.append((role, [Path(p).name for p in images], tools, prompt))
            if role == "review-image":
                rows = []
                for path in images:
                    rows.append(
                        dict(
                            index=counter["n"],
                            path=str(path),
                            observations="saw " + Path(path).name,
                            defects=[],
                            conclusive=True,
                        )
                    )
                    counter["n"] += 1
                return {"images": rows}
            return dict(
                verdict="pass",
                independent="fixture",
                semantics="fixture",
                visual="fixture",
                strength="fixture",
                limitations="fixture",
                images=3,
            )

        paths = [area / name for name in ("a.png", "b.png", "c.png")]
        with patch.object(evaluate, "BATCH_WORKERS", 1), patch.object(
            evaluate, "invoke", side_effect=fake_invoke
        ):
            result = evaluate.ask(area, "VERIFY", paths, None, "op")
        self.assertEqual(result["images"], 3)
        self.assertEqual(
            [(c[0], c[1], c[2]) for c in calls],
            [
                ("review-image", ["a.png", "b.png"], None),
                ("review-image", ["c.png"], None),
                ("review", [], evaluate.READ_ONLY_TOOLS),
            ],
        )
        self.assertIn("saw a.png", calls[-1][3])
        self.assertIn("set images to exactly 3", calls[-1][3])

    def test_pi_agent_config_enables_image_input(self):
        from tools.repair import evaluate

        config = json.loads(evaluate.AGENT_CONFIG.read_text())
        model = config["providers"]["iagent"]["models"][0]
        self.assertEqual(model["id"], "iagent/standard")
        self.assertIn("image", model["input"])
        with tempfile.TemporaryDirectory() as folder:
            evaluate.pi_agent_dir(folder)
            self.assertTrue((Path(folder) / "models.json").is_file())

    def test_process_death(self):
        for point in (*PHASES, "EXPORT", "COPY", "INDEX", "GIT"):
            with self.subTest(point=point):
                root = self.sandbox()
                self.crash(root, point)
                with seed(root) as j:
                    j.out.mkdir(parents=True, exist_ok=True)
                    for name in ("manifest.json", "checkpoint.json", "events.jsonl"):
                        (j.out / name).write_text("broken")
                self.assertEqual(run(root)["verified"], 1)
                self.assertEqual(run(root)["next"], "B")
                self.assertEqual(git(root, "rev-list", "--count", "HEAD"), "2")
                self.assertEqual(git(root, "diff", "--cached", "--name-only"), "user")
                self.assertEqual((root / "notes/A" / FILE).read_text(), "new")
                self.assertEqual(
                    json.loads((root / ".state/snowball/manifest.json").read_text())[
                        "ids"
                    ],
                    ["A", "B"],
                )

    def test_conflicts(self):
        for point in ("VERIFY", "APPLY", "COPY", "COMMIT", "GIT"):
            with self.subTest(point=point):
                root = self.sandbox()
                self.crash(root, point)
                p = root / "notes/A" / FILE
                p.write_text("human")
                with self.assertRaises(ValueError):
                    run(root)
                self.assertEqual(p.read_text(), "human")
                with seed(root) as j:
                    self.assertFalse(list(j.receipts()))

    def test_locks(self):
        root = self.sandbox()
        with seed(root) as j:
            with self.assertRaises(BlockingIOError), seed(root):
                pass
            repair_queue.meta(j.db, "snowball.owner", "stale")
            with self.assertRaises(ValueError), j.tx():
                pass
        self.crash(root, "COMMIT")
        lock = root / ".git/index.lock"
        lock.touch()
        with self.assertRaises(RuntimeError):
            run(root)
        self.assertTrue(lock.exists())
        lock.unlink()
        self.assertEqual(run(root)["verified"], 1)

    def test_unauthorized(self):
        def bad(stage, d):
            (stage / FILE).with_name("publication.json").write_text("published")
            return {}

        root = self.sandbox()
        with self.assertRaisesRegex(ValueError, "out of scope"):
            run(root, evaluator=bad)
        self.assertEqual(
            (root / "notes/A" / FILE).with_name("publication.json").read_text(),
            "reviewing",
        )

    def test_migration_order_and_regression(self):
        root = self.sandbox()
        with seed(root) as j:
            migrate(j.db)
            with self.assertRaises(ValueError):
                j.seed(["A", "A"], "work", "base", 2)
            j.seed(["A", "B"], "work", "base", 2)
            with self.assertRaises(sqlite3.IntegrityError):
                j.db.execute("DELETE FROM sb_events")
            with self.assertRaises(ValueError):
                j.seed(["A", "C"], "work", "base", 2)
        run(root)
        with seed(root) as j:
            j.seed(["A", "B"], "work", "base", 2)
            j.invalidate("A", "rules")
            self.assertEqual(j.next(), "A")
            self.assertEqual(j.snapshot()["stale"], 1)
            j.block(j.start("A"), "no proof")
            self.assertEqual(j.next(), "B")
            self.assertEqual(j.snapshot()["verified"], 0)
            repair_queue.meta(j.db, "snowball.schema", "99")
            with self.assertRaises(ValueError):
                migrate(j.db)

    def test_supervisor_resumes_real_worker_after_git_success(self):
        from tools.repair.snowball import supervise

        root = self.sandbox()
        out = root / ".state/snowball"
        out.mkdir(parents=True)
        code = """import sys
sys.path.insert(0,'tests')
from test_snowball import run,Path
root=Path(sys.argv[1])
run(root, '' if (root/'.state/snowball/backoff.json').exists() else 'GIT')
"""
        delays = []
        self.assertEqual(
            supervise([sys.executable, "-c", code, str(root)], out, delays.append), 0
        )
        self.assertEqual(delays, [30])
        self.assertEqual(git(root, "rev-list", "--count", "HEAD"), "2")
        self.assertEqual(
            json.loads((out / "checkpoint.json").read_text())["verified"], 1
        )
        (out / "STOP").touch()
        self.assertEqual(supervise(["must-not-run"], out), 2)

    def test_preflight_and_blocked_provenance(self):
        root = self.sandbox()
        with seed(root) as j:
            j.seed(["A", "B"], "work", "base", 2)
            j.defer_preflight("A", "uncommitted topic", 0)
            self.assertEqual(j.next(), "B")
            finding = dict(cause="cause", invariant="rule", scope="lesson", id="test")
            attempt = j.start("B")
            j.block(attempt, "no proof", evidence={"audit": {"findings": [finding]}})
            snap = j.snapshot()
            self.assertEqual(
                (snap["current_findings"], snap["unique_findings"]), (0, 1)
            )
            registry = json.loads((j.out / "gotchas.json").read_text())
            self.assertEqual(next(iter(registry.values()))[0]["status"], "unverified")
            self.assertEqual(
                json.loads(
                    (j.out / "evidence/B" / (attempt["op"] + ".json")).read_text()
                )["reason"],
                "no proof",
            )
            j.invalidate("B", "new evidence")
            j.block(
                j.start("B"), "still open", evidence={"audit": {"findings": [finding]}}
            )
            self.assertEqual(j.snapshot()["duplicates"], 1)

    def test_review_outage_replays_proposal_only(self):
        from unittest.mock import patch
        from tools.repair import evaluate

        root = self.sandbox()
        calls = []
        verdict_attempts = []

        def propose(*args):
            calls.append(args[-1])
            return dict(
                outcome="clean",
                math="fixture",
                semantics="fixture",
                limitations="fixture",
                findings=[],
            )

        def evaluate_candidate(stage, operation):
            (stage.parent / "guidance.md").write_text("fixture v1")
            a = evaluate.audit_proposal(j, operation, stage.parent, {"row": "A"})
            verdict_attempts.append(a["outcome"])
            if len(verdict_attempts) == 1:
                (stage / FILE).write_text("interrupted export")
                raise ConnectionError("review usage limit")
            return dict(
                audit=a,
                gates={"ok": True},
                review=dict(
                    verdict="pass",
                    independent="fixture",
                    visual="fixture",
                    strength="fixture",
                ),
            )

        with patch.object(evaluate, "ask", side_effect=propose):
            with seed(root) as j:
                j.seed(["A", "B"], "work", git(root, "rev-parse", "HEAD"), 2)
                with self.assertRaises(ConnectionError):
                    Operation(j, root, "notes/A", lambda: 1, evaluate_candidate).run(
                        "A"
                    )
                op = j.active()["op"]
                self.assertEqual(list(j.receipts()), [])
            with seed(root) as j:
                j.seed(["A", "B"], "work", git(root, "rev-parse", "HEAD"), 2)
                result = Operation(
                    j, root, "notes/A", lambda: 1, evaluate_candidate
                ).run("A")
                self.assertEqual((calls, verdict_attempts), ([op], ["clean", "clean"]))
                self.assertEqual(result["op"], op)
                self.assertEqual((root / "notes/A" / FILE).read_text(), "old")
                self.assertEqual(j.snapshot()["verified"], 1)
                self.assertEqual(git(root, "rev-list", "--count", "HEAD"), "2")

    def test_proposal_scope_and_attachment_separator(self):
        from unittest.mock import patch
        from tools.repair import evaluate
        from tools.repair.transaction import hashes

        root = self.sandbox()
        area = root / "area"
        area.mkdir()
        stage = area / "candidate"
        stage.mkdir()
        guide = area / "guidance.md"
        guide.write_text("before")
        with seed(root) as j:
            j.seed(["A", "B"], "work", "base", 2)
            op = j.start("A", before=hashes(stage))
            op = j.advance(op, "STAGE")
            good = dict(
                outcome="clean",
                math="fixture",
                semantics="fixture",
                limitations="fixture",
                findings=[],
            )
            with patch.object(evaluate, "ask", return_value=good) as ask:
                for info in (1, 1, 2):
                    evaluate.audit_proposal(j, op, area, info)
                self.assertEqual(ask.call_count, 2)
                guide.write_text("after")
                evaluate.audit_proposal(j, op, area, 2)
                self.assertEqual(ask.call_count, 3)
                (stage / "changed").touch()
                with self.assertRaisesRegex(ValueError, "pristine"):
                    evaluate.audit_proposal(j, op, area, 2)
                with self.assertRaisesRegex(ValueError, "stale"):
                    evaluate.audit_proposal(j, dict(op, op="stale"), area, 2)
            with patch.object(evaluate.subprocess, "Popen") as start:
                start.return_value.poll.return_value = 1
                start.return_value.returncode = 1
                with self.assertRaises(ConnectionError):
                    evaluate.ask(area, "fixture", [area / "card.png"], j, op["op"])
                cmd = start.call_args.args[0]
                self.assertEqual(cmd[0], "pi")
                agent = Path(cmd[cmd.index("--agent-dir") + 1])
                self.assertTrue(agent.is_absolute())
                self.assertEqual(
                    [cmd[cmd.index(f) + 1] for f in ("--provider", "--model")],
                    ["iagent", "iagent/standard"],
                )
                self.assertIn("--thinking", cmd)
                self.assertIn("--print", cmd)
                self.assertIn("--offline", cmd)
                self.assertIn("--no-approve", cmd)
                self.assertEqual(
                    cmd[cmd.index("--tools") + 1], evaluate.READ_ONLY_TOOLS
                )
                self.assertEqual(
                    cmd[-3:],
                    [
                        "--",
                        "@" + str(area / "card.png"),
                        evaluate.RULES + "fixture",
                    ],
                )
                self.assertNotIn("codex", cmd)
                self.assertIs(start.call_args.kwargs["stdin"], evaluate.subprocess.DEVNULL)
