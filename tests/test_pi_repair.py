import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import pi_repair as runner
from build_site import copy_reading_figures
from note_queue import worker


class RepairTests(unittest.TestCase):
    def test_probe_flags_text_flush_against_left_border(self):
        from playwright.sync_api import sync_playwright

        bad = (
            '<article class="card" data-mode="student-feed"><div class="content">'
            '<div class="takeaway" style="border-left:4px solid #000;padding:0">flush</div>'
            "</div></article>"
        )
        good = bad.replace("padding:0", "padding:0 24px")
        with sync_playwright() as pw:
            browser = pw.chromium.launch()
            page = browser.new_page(viewport={"width": 1200, "height": 1500})
            errors, _ = runner.probe(page, bad)
            self.assertTrue(any("flush against left border" in x for x in errors[1]))
            errors, _ = runner.probe(page, good)
            self.assertFalse(any("flush against left border" in x for x in errors.get(1, [])))
            browser.close()

    def test_mtext_leading_space_is_preserved(self):
        from playwright.sync_api import sync_playwright

        css = (
            Path(__file__).resolve().parents[1]
            / ".pi/skills/math-note-design/assets/card.css"
        ).read_text()
        html = (
            "<!doctype html><meta charset='utf-8'><style>"
            + css
            + "</style><math id='a'><mn>7</mn><mtext> cm</mtext></math>"
            + "<math id='b'><mn>7</mn><mtext>cm</mtext></math>"
        )
        with sync_playwright() as pw:
            browser = pw.chromium.launch()
            page = browser.new_page()
            page.set_content(html, wait_until="load")
            page.evaluate("document.fonts.ready")
            widths = page.evaluate(
                """() => ['a','b'].map(id => document.querySelector('#'+id).getBoundingClientRect().width)"""
            )
            self.assertGreater(widths[0], widths[1] + 2)
            browser.close()

    def test_deck_title_change_and_footer_sizes(self):
        decks = {
            (lang, platform): {
                "title": "Old title",
                "goal": "Old goal",
                "cards": [{"title": "Old", "layout": "concept"}],
            }
            for lang in runner.LANGS
            for platform in ("wechat", "douyin", "xiaohongshu")
        }
        runner.apply_changes(
            decks,
            {
                "en.title": "Hundred chart",
                "zh-CN.title": "百数表",
                "en.goal": "State the place-value rule.",
                "zh-CN.goal": "说出数位规则。",
            },
        )
        for (lang, _), deck in decks.items():
            self.assertEqual(deck["title"], "Hundred chart" if lang == "en" else "百数表")
            self.assertEqual(
                deck["goal"],
                "State the place-value rule." if lang == "en" else "说出数位规则。",
            )
        for key in ("en.cards", "en", "en.title.bad", "en.goal.bad"):
            with self.assertRaises(ValueError):
                runner.apply_changes(decks, {key: "x"})
        with self.assertRaises(ValueError):
            runner.apply_changes(decks, {"en.goal": "x" * 121})

        from playwright.sync_api import sync_playwright

        sys.path.insert(
            0,
            str(
                Path(__file__).resolve().parents[1]
                / ".pi/skills/math-note-design/scripts"
            ),
        )
        from build import build

        deck = json.loads(
            (
                Path(__file__).resolve().parents[1]
                / ".pi/skills/math-note-design/examples/student-feed.json"
            ).read_text(encoding="utf-8")
        )
        html = build(deck)
        with sync_playwright() as pw:
            browser = pw.chromium.launch()
            page = browser.new_page()
            page.set_content(html, wait_until="load")
            sizes = page.evaluate(
                """() => Object.fromEntries(
                    ['.brand-name','.brand-platform','.brand-id','.page-index'].map(
                        s => [s, getComputedStyle(document.querySelector(s)).fontSize]
                    )
                )"""
            )
            self.assertEqual(
                sizes,
                {
                    ".brand-name": "32px",
                    ".brand-platform": "30px",
                    ".brand-id": "30px",
                    ".page-index": "28px",
                },
            )
            browser.close()

    def test_series_long_header_wraps_without_interleaving(self):
        from playwright.sync_api import sync_playwright

        sys.path.insert(
            0,
            str(Path(__file__).resolve().parents[1] / ".pi/skills/math-note-design/scripts"),
        )
        from build import build

        deck = json.loads(
            (
                Path(__file__).resolve().parents[1]
                / ".pi/skills/math-note-design/examples/student-feed.json"
            ).read_text(encoding="utf-8")
        )
        def measure(series):
            deck["series"] = series
            html = build(deck)
            with sync_playwright() as pw:
                browser = pw.chromium.launch()
                page = browser.new_page(viewport={"width": 1200, "height": 1500})
                page.set_content(html, wait_until="load")
                page.evaluate("document.fonts.ready")
                info = page.evaluate(
                    """() => {
                        const h = document.querySelector('.card header');
                        const spans = h.querySelectorAll('span');
                        return {
                            cls: h.className,
                            overflow: h.scrollWidth - h.clientWidth,
                            left: spans[0].getBoundingClientRect().toJSON(),
                            right: spans[1].getBoundingClientRect().toJSON(),
                        };
                    }"""
                )
                browser.close()
                return info

        normal = measure("Primary maths · Grade One · add and subtract within 100")
        self.assertEqual(normal["cls"], "")
        self.assertLessEqual(normal["overflow"], 1)
        self.assertGreaterEqual(normal["right"]["top"], normal["left"]["bottom"] - 1)
        long = measure("Upper secondary supplement · Statistical inference and data modelling")
        self.assertEqual(long["cls"], "series-long")
        self.assertLessEqual(long["overflow"], 1)
        self.assertGreaterEqual(long["right"]["top"], long["left"]["bottom"] - 1)

    def test_wrapped_header_passes_audit_probe(self):
        from playwright.sync_api import sync_playwright

        root = Path(__file__).resolve().parents[1]
        sys.path.insert(0, str(root / ".pi/skills/math-note-design/scripts"))
        from build import build
        from audit import AUDIT_JS

        deck = json.loads(
            (root / ".pi/skills/math-note-design/examples/student-feed.json").read_text(
                encoding="utf-8"
            )
        )
        deck["series"] = "Primary maths · Grade One · add and subtract within 100"
        with sync_playwright() as pw:
            browser = pw.chromium.launch()
            page = browser.new_page(viewport={"width": 1200, "height": 1500})
            page.set_content(build(deck), wait_until="load")
            page.evaluate("document.fonts.ready")
            rows = page.evaluate(AUDIT_JS)
            browser.close()
        self.assertTrue(rows)
        self.assertFalse(
            any("header metadata overflow" in row["errors"] for row in rows), rows
        )

    def test_only_known_prose(self):
        decks = {(lang, platform): {"cards": [{"lead": "old", "formula": "<math/>"}]}
                 for lang in runner.LANGS for platform in ("wechat", "douyin", "xiaohongshu")}
        runner.apply_changes(decks, {"en.1.lead": "new", "zh-CN.1.lead": "新"})
        for (lang, _), deck in decks.items():
            self.assertEqual(deck["cards"][0]["lead"], "new" if lang == "en" else "新")
        for key in ("en.1.formula", "en.0.lead", "../file", "en.1.cue"):
            with self.assertRaises(ValueError):
                runner.apply_changes(decks, {key: "bad"})
        with self.assertRaises(ValueError):
            runner.apply_changes(decks, {"en.1.lead": "<script>bad</script>"})

    def test_retain_auxiliary_figure_and_reject_hash_drift(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / "figures").mkdir()
            (root / "out").mkdir()
            img = root / "figures/fig-01.png"
            Image.new("RGB", (16, 16)).save(img)
            page = root / "note.html"
            page.write_text('<img src="figures/fig-01.png" alt="x &lt; y">')
            runner.preserve_figures(root)
            page.write_text("<main></main>")
            result = copy_reading_figures(page, page.read_text(), root / "out")
            self.assertEqual(result[0]["alt"], "x < y")
            Image.new("RGB", (32, 32)).save(img)
            with self.assertRaises(ValueError):
                copy_reading_figures(page, page.read_text(), root / "out")

    def test_snapshot_shards(self):
        jobs = runner.queue()
        self.assertEqual(len(jobs), len(set(x["topic"] for x in jobs)))
        self.assertTrue(all(worker(x["topic"]) == x["worker"] for x in jobs))

    def test_confirm_never_pushes_to_remote(self):
        row = runner.queue()[0]
        topic = row["topic"]
        rel = str(runner.note_dir(runner.ROWS[topic]).relative_to(runner.ROOT))
        title = f"notes({topic}): reconcile bilingual explanations and regenerate six verified exports"

        def fake_git(*args):
            if args == ("rev-parse", "HEAD"):
                return "c1"
            if args == ("rev-list", "b1..c1"):
                return "c1"
            if args[:3] == ("log", "-1", "--format=%s"):
                return title
            if args == ("-c", "core.quotepath=false", "diff", "--name-only", "c1^", "c1"):
                return f"{rel}/en/wechat/content.json"
            raise AssertionError(args)

        with tempfile.TemporaryDirectory() as d, patch.object(runner, "STATE", Path(d)), \
                patch.object(runner, "PROGRESS", Path(d) / "progress"), \
                patch.object(runner, "git", side_effect=fake_git):
            journal = Path(d) / "pending.json"
            journal.write_text(json.dumps(dict(base="b1", entries=[dict(topic=topic, path=None, commit="c1")])))
            runner.confirm(topic)
            self.assertFalse(journal.exists())

    def test_prose_token_gate_after_skill_check(self):
        decks = {(lang, "xiaohongshu"): {"cards": [{"lead": lead}]}
                 for lang, lead in (("zh-CN", "用 30°、45°、60°"), ("en", "Use special angles"))}
        with patch.object(runner, "check"):
            with self.assertRaisesRegex(ValueError, "mismatches"):
                runner.parity(decks)
            decks["en", "xiaohongshu"]["cards"][0]["lead"] = "Use 30°, 45°, 60°"
            runner.parity(decks)

    def test_single_language_edit_has_exact_field_limits(self):
        cards = [{"lead": "old", "cue": "try", "blocks": [{"title": "hint"}]}]
        self.assertEqual(runner.editable(cards), {"1.lead": 160, "1.cue": 20, "1.1.title": 60})
        decks = {("en", "wechat"): {"cards": cards}}
        runner.apply_changes(decks, {"en.1.lead": "new"})
        self.assertEqual(cards[0]["lead"], "new")
        for edit in ({"en.1.caption": "missing"}, {"en.1.cue": "x"*21},
                     {"en.1.1.title": "x"*61}, {"en.1.lead": "new"}):
            with self.assertRaises(ValueError):
                runner.apply_changes(decks, edit)

    def test_pilot_isolated_bounded_and_concurrent(self):
        from threading import Barrier
        jobs = runner.queue()
        topics = [next(j["topic"] for j in jobs if j["worker"] == w) for w in (0, 1)]
        barrier = Barrier(2, timeout=5)

        def prepare(job, root, attempts):
            self.assertEqual(attempts, 1)
            barrier.wait()
            runner.event(job["topic"], "blocked", progress=root / "progress")

        with tempfile.TemporaryDirectory() as d, patch.object(runner, "STATE", Path(d)), \
                patch.object(runner, "prepare", side_effect=prepare) as call, \
                patch.object(runner, "publish") as publish, patch.object(runner, "git", return_value="head"):
            for invalid in ([], topics * 2, ["../bad"]):
                with self.assertRaises(ValueError):
                    runner.pilot(invalid)
            folder = runner.pilot(topics, 1)
            self.assertEqual(call.call_count, 2)
            self.assertEqual(runner.read(folder / "summary.json"), dict.fromkeys(topics, "blocked"))
            publish.assert_not_called()

    def test_no_edit_requires_evidence_and_independent_review(self):
        plan = {"changes": {}, "reason": "reason with page numbers", "math": "independent derivation"}
        row = runner.queue()[0]
        base = {"xhs-en": dict(reading={}, source={}, drift=True, hard=[])}
        with tempfile.TemporaryDirectory() as d, patch.object(runner, "STATE", Path(d)), \
                patch.object(runner, "diagnose", return_value=base), \
                patch.object(runner, "propose", return_value=plan), \
                patch.object(runner, "second_opinion", return_value="verified") as verify:
            record = Path(d) / "progress" / (row["topic"] + ".json")
            runner.prepare(row, Path(d), 1)
            self.assertEqual(runner.read(record)["state"], "blocked")
            verify.assert_not_called()
            base["xhs-en"]["drift"] = False
            runner.prepare(row, Path(d), 1)
            self.assertEqual(runner.read(record)["state"], "unchanged")
            verify.assert_called_once()

    def test_fingerprint_detects_stale_and_linked_files(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            src = root / "note.html"
            src.write_text("a")
            first = runner.fingerprint(root)
            src.write_text("b")
            self.assertNotEqual(first, runner.fingerprint(root))
            (root / "other").symlink_to(src)
            with self.assertRaises(ValueError):
                runner.fingerprint(root)

    def test_provider_redaction_and_model(self):
        from subprocess import CompletedProcess
        response = CompletedProcess([], 1, "", "429 request failed sensitive detail")
        with patch.object(runner.subprocess, "run", return_value=response) as run:
            with self.assertRaisesRegex(RuntimeError, r"^Pi rate limit failure .exit 1.$"):
                runner.invoke_pi("test", Path.cwd())
            args = run.call_args.args[0]
            self.assertEqual(args[1:7], ["--provider", "iagent", "--model", "iagent/standard",
                                        "--thinking", "high"])
            self.assertIn("--no-tools", args)
            self.assertIn("--no-mcp", args)

    def test_unsafe_production_start_rejected(self):
        from contextlib import redirect_stderr
        from io import StringIO
        with patch.object(runner, "run") as run, redirect_stderr(StringIO()):
            for args in (["run"], ["run", "--push"],
                         ["pilot", "--topics", "X", "--push"], ["status", "--push"]):
                with patch.object(sys, "argv", ["pi_repair.py", *args]), self.assertRaises(SystemExit):
                    runner.main()
            run.assert_not_called()

    def test_later_pass_does_not_erase_prior_objection_or_filtered_edits(self):
        row = runner.queue()[0]
        with tempfile.TemporaryDirectory() as d, patch.object(runner, "STATE", Path(d)), \
                patch.object(runner, "diagnose", return_value={}), \
                patch.object(runner, "propose", return_value={"changes": {"en.1.title": "Title"}}), \
                patch.object(runner, "filter_changes", side_effect=lambda _, plan: plan), \
                patch.object(runner, "candidate", return_value={}), patch.object(runner, "export"), \
                patch.object(runner, "validate_ready"), \
                patch.object(runner, "second_opinion", side_effect=[
                    ValueError("review: missing condition"), "recomputed"]) as verify:
            self.assertIsNone(runner.prepare(row, Path(d), 2))
            status = runner.read(Path(d) / "progress" / (row["topic"] + ".json"))
            self.assertEqual(status["state"], "partial")
            self.assertEqual(status["prior_concerns"], ["review: missing condition"])
            self.assertEqual(verify.call_args.args[-1], status["prior_concerns"])
            verify.side_effect = None
            verify.return_value = "recomputed"
            with patch.object(runner, "filter_changes", return_value={"discarded": ["en.2.1.text"]}):
                self.assertIsNone(runner.prepare(row, Path(d), 1))
            status = runner.read(Path(d) / "progress" / (row["topic"] + ".json"))
            self.assertEqual(status["state"], "partial")
            self.assertEqual(status["discarded"], ["en.2.1.text"])

    def test_number_mismatch_reports_the_exact_field(self):
        base = {(lang, "xiaohongshu"): {"cards": [{"lead": "1"}]} for lang in runner.LANGS}
        with patch.object(runner, "originals", return_value=base), patch.object(runner, "parity"):
            with self.assertRaisesRegex(ValueError, "en.1.lead.*numeric"):
                runner.filter_changes("example", {"changes": {"en.1.lead": "2"}})

    def test_prompt_includes_source_limits_and_skill_page_budget(self):
        job = next(j for j in runner.queue() if j["topic"] == "JUN-G06-S2-C08-003")
        payload = json.loads(runner.prompt(job).splitlines()[-1])
        self.assertEqual(payload["editable_limits"]["en"]["1.lead"], 160)
        self.assertIsInstance(payload["page_room"]["en"]["1"], (float, int))
        self.assertIn("en_gallery_alt", payload["material"])

    def test_streaming_shards_preserve_holds_and_skip_pushed(self):
        from threading import Event
        release = Event()
        jobs = [{"topic": topic, "worker": i} for topic, i in
                [("old", 0), ("hold", 1), ("slow", 0), ("fast", 1), ("next", 1)]]
        records = {"old": {"state": "pushed"}, "hold": {"state": "partial"}}

        def prepare(job):
            if job["topic"] == "slow":
                self.assertTrue(release.wait(5))
            return None

        with tempfile.TemporaryDirectory() as d, patch.object(runner, "STATE", Path(d)), \
                patch.object(runner, "prepare", side_effect=prepare):
            stream = runner.scheduled(jobs, records, None)
            try:
                self.assertEqual(next(stream), ("fast", None))
                self.assertEqual(next(stream), ("next", None))
            finally:
                release.set()
            self.assertEqual(list(stream), [("slow", None)])
            (Path(d) / "STOP").touch()
            self.assertEqual(list(runner.scheduled(jobs, records, None)), [])

    def test_summary_distinguishes_review_from_completed(self):
        records = {str(i): {"state": s} for i, s in enumerate(
            ("pushed", "unchanged", "partial", "blocked", "paused", "ready"))}
        stats = runner.summary(range(7), records)
        self.assertEqual((stats["complete"], stats["needs_review"], stats["remaining"]), (2, 2, 3))
        self.assertEqual(stats["unstarted"], 1)

    def test_network_retry_and_no_auth_retry(self):
        with tempfile.TemporaryDirectory() as d, patch.object(runner, "STATE", Path(d)), \
                patch.object(runner.time, "sleep"), patch.object(runner, "invoke_pi") as invoke:
            invoke.side_effect = [runner.TransientPiError("rate limit"), {"ok": True}]
            self.assertTrue(runner.call_pi("test", Path(d))["ok"])
            invoke.side_effect = RuntimeError("auth")
            with self.assertRaisesRegex(RuntimeError, "auth"):
                runner.call_pi("test", Path(d))
            self.assertEqual(invoke.call_count, 3)

    def test_scope_refuses_unlisted_note(self):
        with tempfile.TemporaryDirectory() as d, patch.object(runner, "ROOT", Path(d)):
            (Path(d) / "notes").mkdir()
            (Path(d) / "notes/content.json").write_text("{}")
            with self.assertRaisesRegex(RuntimeError, "coverage mismatch"):
                runner.check_scope([])

    def test_held_on_resume_after_prior_review_concern(self):
        row = runner.queue()[0]
        with tempfile.TemporaryDirectory() as d, patch.object(runner, "STATE", Path(d)), \
                patch.object(runner, "diagnose", return_value={}), \
                patch.object(runner, "propose", return_value={"changes": {}, "reason": "existing condition",
                                                            "math": "verified example"}), \
                patch.object(runner, "second_opinion", return_value="reviewed"):
            path = Path(d) / "progress" / (row["topic"] + ".json")
            runner.write(path, {"prior_concerns": ["missed boundary"], "state": "paused"})
            runner.prepare(row, Path(d), 1)
            self.assertEqual(runner.read(path)["state"], "blocked")

    def test_generic_error_is_recorded_and_skipped(self):
        row = runner.queue()[0]
        with tempfile.TemporaryDirectory() as d, patch.object(runner, "STATE", Path(d)), \
                patch.object(runner, "diagnose", return_value={}), \
                patch.object(runner, "propose", side_effect=RuntimeError("export crashed")):
            self.assertIsNone(runner.prepare(row, Path(d), 1))
            status = runner.read(Path(d) / "progress" / (row["topic"] + ".json"))
            self.assertEqual(status["state"], "error")
            log = (Path(d) / "errors.jsonl").read_text(encoding="utf-8").splitlines()
            record = json.loads(log[0])
            self.assertEqual((record["topic"], record["stage"]), (row["topic"], "prepare"))
            self.assertIn("export crashed", record["error"])

    def test_global_pi_outage_still_pauses(self):
        row = runner.queue()[0]
        with tempfile.TemporaryDirectory() as d, patch.object(runner, "STATE", Path(d)), \
                patch.object(runner, "diagnose", return_value={}), \
                patch.object(runner, "propose",
                             side_effect=RuntimeError("Pi temporarily unavailable; resume from checkpoint")):
            with self.assertRaisesRegex(RuntimeError, "temporarily unavailable"):
                runner.prepare(row, Path(d), 1)
            status = runner.read(Path(d) / "progress" / (row["topic"] + ".json"))
            self.assertEqual(status["state"], "paused")

    def test_confirm_marks_every_journaled_topic_committed(self):
        row = runner.queue()[0]
        topic = row["topic"]
        rel = str(runner.note_dir(runner.ROWS[topic]).relative_to(runner.ROOT))
        title = f"notes({topic}): reconcile bilingual explanations and regenerate six verified exports"

        def fake_git(*args):
            if args == ("rev-parse", "HEAD"):
                return "c1"
            if args == ("rev-list", "b0..c1"):
                return "c1"
            if args[:3] == ("log", "-1", "--format=%s"):
                return title
            if args == ("-c", "core.quotepath=false", "diff", "--name-only", "c1^", "c1"):
                return f"{rel}/en/wechat/content.json"
            raise AssertionError(args)

        with tempfile.TemporaryDirectory() as d, patch.object(runner, "STATE", Path(d)), \
                patch.object(runner, "PROGRESS", Path(d) / "progress"), \
                patch.object(runner, "git", side_effect=fake_git):
            journal = Path(d) / "pending.json"
            journal.write_text(json.dumps(dict(base="b0", entries=[dict(topic=topic, path=None, commit="c1")])))
            runner.confirm(topic)
            self.assertFalse(journal.exists())
            self.assertEqual(runner.read(Path(d) / "progress" / (topic + ".json"))["state"], "committed")

    def test_legacy_pushed_records_migrate_to_local_commit_semantics(self):
        self.assertEqual(runner.normalize({"state": "pushed"}), {"state": "committed"})
        self.assertIn("committed", runner.DONE)
        self.assertNotIn("pushed", runner.DONE)
        stats = runner.summary(range(1), {"a": {"state": "pushed"}})
        self.assertEqual((stats["complete"], stats["remaining"]), (1, 0))

    def test_journal_tolerates_controller_commits_above_it(self):
        row = runner.queue()[0]
        topic = row["topic"]
        rel = str(runner.note_dir(runner.ROWS[topic]).relative_to(runner.ROOT))
        title = f"notes({topic}): reconcile bilingual explanations and regenerate six verified exports"
        messages = {"c1": title, "infra": "fix(repair): controller change"}

        def fake_git(*args):
            if args == ("rev-list", "b0..head"):
                return "infra\nc1"
            if args[:3] == ("log", "-1", "--format=%s"):
                return messages[args[3]]
            if args == ("-c", "core.quotepath=false", "diff", "--name-only", "c1^", "c1"):
                return f"{rel}/en/wechat/content.json"
            raise AssertionError(args)

        journal = dict(base="b0", entries=[dict(topic=topic, path=None, commit="c1")])
        with patch.object(runner, "git", side_effect=fake_git):
            entries = runner.resolve_entries(journal, "head")
        self.assertEqual([entry["commit"] for entry in entries], ["c1"])

    def test_error_state_counts_as_needs_review(self):
        stats = runner.summary(range(2), {"a": {"state": "error"}, "b": {"state": "pushed"}})
        self.assertEqual((stats["complete"], stats["needs_review"], stats["remaining"]), (1, 1, 0))

    def test_legacy_single_entry_journal_still_resolves(self):
        row = runner.queue()[0]
        topic = row["topic"]
        rel = str(runner.note_dir(runner.ROWS[topic]).relative_to(runner.ROOT))
        title = f"notes({topic}): reconcile bilingual explanations and regenerate six verified exports"

        def fake_git(*args):
            if args == ("rev-list", "b0..head"):
                return "c1"
            if args == ("rev-list", "--reverse", "b0..head"):
                return "c1"
            if args[:3] == ("log", "-1", "--format=%s"):
                return title
            if args == ("-c", "core.quotepath=false", "diff", "--name-only", "c1^", "c1"):
                return f"{rel}/en/wechat/content.json"
            raise AssertionError(args)

        journal = dict(topic=topic, path="/tmp/ready", base="b0")
        with patch.object(runner, "git", side_effect=fake_git):
            entries = runner.resolve_entries(journal, "head")
        self.assertEqual(entries, [dict(topic=topic, path="/tmp/ready", commit="c1")])

    def test_git_retries_index_lock_contention(self):
        from subprocess import CompletedProcess
        ok = CompletedProcess(["git", "status"], 0, "clean", "")
        busy = CompletedProcess(["git", "status"], 128, "", "fatal: Unable to create '.git/index.lock': File exists.")
        with patch.object(runner.subprocess, "run", side_effect=[busy, ok]) as run, \
                patch.object(runner.time, "sleep") as sleep:
            self.assertEqual(runner.git("status"), "clean")
        self.assertEqual(run.call_count, 2)
        sleep.assert_called_once()

    def test_failure_preserves_checkout_and_pending_receipt(self):
        topic = "ALE-P3-C01-06"
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            state = root / "state"
            ready = state / (topic + "-work") / "ready"
            folder = root / "notes" / topic
            ready.mkdir(parents=True)
            folder.mkdir(parents=True)
            runner.write(state / "progress" / (topic + ".json"), {
                "state": "ready", "path": str(ready), "source_hash": runner.fingerprint(folder),
                "ready_hash": runner.fingerprint(ready)})
            calls = []

            def fail(*args):
                calls.append(args)
                if args[0] == "branch":
                    return "main"
                if args[0] == "status":
                    return ""
                if args[0] == "rev-parse":
                    return "base"
                if args[0] == "add":
                    (root / "human").write_text("unrelated change")
                    raise RuntimeError("staging interrupted")
                self.fail(args)

            with patch.object(runner, "ROOT", root), patch.object(runner, "STATE", state), \
                    patch.object(runner, "PROGRESS", state / "progress"), \
                    patch.object(runner, "note_dir", return_value=folder), patch.object(runner, "validate_ready"), \
                    patch.object(runner, "git", side_effect=fail):
                with self.assertRaisesRegex(RuntimeError, "pending local commit"):
                    runner.publish(topic, ready)
                self.assertEqual((root / "human").read_text(), "unrelated change")
                self.assertTrue((state / "STOP").exists())
                self.assertEqual(runner.read(state / "pending.json")["entries"][0]["topic"], topic)
                self.assertEqual(calls[-1][0], "add")

    def test_crash_before_sha_recorded_resolves_only_exact_local_commit(self):
        topic = "ALE-P3-C01-06"
        rel = runner.note_dir(runner.ROWS[topic]).relative_to(runner.ROOT)
        title = f"notes({topic}): reconcile bilingual explanations and regenerate six verified exports"
        journal = {"base": "b0", "entries": [{"topic": topic, "path": None}]}
        with patch.object(runner, "git", side_effect=["c1", title, f"{rel}/en/wechat/review.md"]):
            self.assertEqual(runner.resolve_entries(journal, "c1")[0]["commit"], "c1")
        with patch.object(runner, "git", side_effect=["c1", title, "README.md"]):
            with self.assertRaisesRegex(RuntimeError, "unrelated"):
                runner.resolve_entries(journal, "c1")

    def test_error_with_staging_is_retryable_on_resume(self):
        jobs = [{"topic": "one", "worker": 0}, {"topic": "two", "worker": 1}]
        records = {"one": {"state": "error", "retryable": True, "path": "/tmp/one/ready"},
                   "two": {"state": "error", "error": "prepare failed"}}
        with tempfile.TemporaryDirectory() as d, patch.object(runner, "STATE", Path(d)), \
                patch.object(runner, "prepare", return_value=None) as prepare:
            results = dict(runner.scheduled(jobs, records, None))
        self.assertEqual(results, {"one": Path("/tmp/one/ready")})
        prepare.assert_not_called()


class ReadingMapTests(unittest.TestCase):
    TOPICS = ["ALE-P3-C" + suffix for suffix in (
        "01-06", "01-07", "02-01", "02-03", "03-01", "03-02", "03-03", "04-01", "04-02", "04-03")]

    def test_ten_p3_mappings_survive_reconciliation_in_all_slots(self):
        import shutil
        for topic in self.TOPICS:
            ctx = runner.inputs(topic)
            for lang in runner.LANGS:
                for platform in runner.PLATFORM_SLOTS:
                    with self.subTest(topic=topic, lang=lang, platform=platform), tempfile.TemporaryDirectory() as temp:
                        folder = runner.note_dir(runner.ROWS[topic]) / lang / platform
                        cards = runner.read(folder / "content.json")["cards"]
                        mapped, aligned, gallery = runner.reading.collect(folder, cards)
                        expected = [1, 2, *range(4, len(cards)+2)]
                        extra = ctx[lang + "_reading_only"]["fig-01.png"]
                        self.assertEqual(extra["page"], 3)
                        self.assertEqual(extra["source_to_reading"], expected)
                        self.assertTrue(extra["lead"] and extra["title"] and extra["caption"])
                        if mapped:
                            self.assertEqual(mapped, expected)
                            self.assertEqual(len(aligned), len(cards))
                            self.assertIn(cards[2]["title"], aligned[2])
                            self.assertNotIn(extra["title"], aligned[2])
                        stage = Path(temp)
                        for name in ("note.html", "content.json", "illustrations.json"):
                            if (folder / name).exists():
                                shutil.copyfile(folder / name, stage / name)
                        shutil.copytree(folder / "figures", stage / "figures")
                        runner.preserve_figures(stage)
                        (stage / "note.html").write_text(runner.build(runner.read(stage / "content.json")))
                        self.assertEqual(runner.reading.gallery(stage), gallery)
                        self.assertEqual(gallery[0]["reading_only"], extra)

    def test_ambiguous_unsupported_or_moved_source_pages_fail_closed(self):
        def card(title, layout="concept", body=""):
            return (f'<article data-layout="{layout}" data-purpose="explain"><div class="content">'
                    f'<h1>{title}</h1>{body}</div><footer></footer></article>')
        cards = [dict(title=t, layout="concept", purpose="explain") for t in ("A", "B")]
        a, b = card("A"), card("B")
        extra = card("C", "visual", '<p class="lead">x &lt; y</p><figure class="figure">'
                     '<img src="figures/fig-01.png" width="10" height="20" alt="OK">'
                     '<figcaption>OK</figcaption></figure>')
        indices, detail = runner.reading.page_map(cards, a + extra + b)
        self.assertEqual(indices, [1, 3])
        self.assertEqual(detail["fig-01.png"]["lead"], "x < y")
        for body in (a + a + b, b + extra + a, a + extra + extra + b, a, a + card("C") + b,
                     a + extra.replace("</p>", "</p><p>unmapped text</p>") + b,
                     a + extra.replace('alt="OK"', 'alt="different"') + b):
            with self.assertRaisesRegex(ValueError, "reading card mismatch"):
                runner.reading.page_map(cards, body)

    def test_gallery_renders_the_preserved_explanation_as_escaped_text(self):
        from build_site import assets_gallery
        asset = dict(route="downloads/ID/douyin-en", title="Lesson", status="reviewing", language="en",
                     platform="douyin", files=[], width=1080, height=1440,
                     illustrations=[dict(name="fig-01.png", alt="x < y",
                                         reading_only=dict(title="A & B", lead="x < y <script>"))])
        markup = assets_gallery("topics/ID/index.html", asset)
        self.assertIn("<summary>A &amp; B</summary>", markup)
        self.assertIn("<p>x &lt; y &lt;script&gt;</p>", markup)
        self.assertIn("<figcaption>x &lt; y</figcaption>", markup)
