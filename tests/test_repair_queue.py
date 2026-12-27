"""Regression tests for the durable repair queue and the two-worker controller."""
import json
import sqlite3
import sys
import tempfile
import threading
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import pi_repair as runner
import repair_queue as rq


def fake_git(*args, **kwargs):
    return "main" if args[:2] == ("branch", "--show-current") else "head"


def snapshot(directory, topics):
    path = Path(directory) / "queue.jsonl"
    path.write_text("\n".join(json.dumps({"topic": t, "worker": i % 2, "priority": i % 3,
                                           "issues": {"layout": ["xhs-en@1"]}})
                              for i, t in enumerate(topics)) + "\n", encoding="utf-8")
    return path


class QueueTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.snap = snapshot(self.root, ["A", "B", "C", "D", "E"])
        self.progress = self.root / "progress"
        self.progress.mkdir()
        self.db = rq.connect(self.root)
        self.slots = ["zh-CN/xiaohongshu", "zh-CN/douyin", "zh-CN/wechat",
                      "en/xiaohongshu", "en/douyin", "en/wechat"]

    def tearDown(self):
        self.db.close()
        self.tmp.cleanup()

    def legacy(self, topic, state, **extra):
        payload = dict(topic=topic, state=state, updated=1, **extra)
        (self.progress / f"{topic}.json").write_text(json.dumps(payload))

    def test_seed_is_idempotent_deduplicated_and_covers_six_variants(self):
        self.legacy("A", "pushed", commit="sha-a")
        self.assertEqual(rq.seed(self.db, self.snap, self.progress, self.slots, ["B"]), 5)
        self.assertEqual(rq.seed(self.db, self.snap, self.progress, self.slots, ["B"]), 0)
        self.assertEqual(rq.stats(self.db)["total"], 5)
        rows = {r["topic"]: r for r in rq.rows(self.db)}
        self.assertEqual(rows["A"]["state"], "committed")
        self.assertEqual(rows["A"]["commit_sha"], "sha-a")
        self.assertEqual(rows["B"]["tier"], 1, "recorded mathematical defect comes first")
        variants = self.db.execute("SELECT COUNT(*) FROM variants WHERE topic='A'").fetchone()[0]
        self.assertEqual(variants, 6)
        duplicates = self.db.execute("SELECT topic FROM topics GROUP BY topic HAVING COUNT(*) > 1").fetchall()
        self.assertEqual(duplicates, [])

    def test_priority_order_and_legacy_tiers(self):
        self.legacy("A", "unchanged")
        self.legacy("B", "blocked")
        self.legacy("C", "partial")
        self.legacy("D", "pushed", commit="x")
        rq.seed(self.db, self.snap, self.progress, self.slots, ["E"])
        order = [r["topic"] for r in rq.rows(self.db)]
        self.assertEqual(order, ["E", "B", "C", "D", "A"], "math > blocked > partial > refinement > verify")

    def test_atomic_claim_hands_each_topic_to_exactly_one_worker(self):
        rq.seed(self.db, self.snap, self.progress, self.slots)
        seen, lock = [], threading.Lock()

        def worker(index):
            while True:
                job = rq.claim(self.db, f"owner-{index}", index)
                if job is None:
                    return
                with lock:
                    seen.append(job["topic"])

        threads = [threading.Thread(target=worker, args=(i,)) for i in range(4)]
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join()
        self.assertEqual(sorted(seen), ["A", "B", "C", "D", "E"])
        self.assertEqual(len(seen), len(set(seen)), "no topic is claimed twice")
        self.assertIsNone(rq.claim(self.db, "late", 0), "a drained round stays drained")

    def test_lease_is_exclusive_beats_and_expires(self):
        rq.seed(self.db, self.snap, self.progress, self.slots)
        job = rq.claim(self.db, "w0", 0, now=1000)
        other = rq.claim(self.db, "w1", 1, now=1000)
        self.assertNotEqual(other["topic"], job["topic"], "a live lease blocks a second claim on that topic")
        self.assertTrue(rq.beat(self.db, job["topic"], "w0", now=1500))
        self.assertFalse(rq.beat(self.db, job["topic"], "w1", now=1500), "only the lease owner heartbeats")
        self.assertEqual(rq.reclaim(self.db, now=1500), [], "a heartbeat keeps the lease alive")
        stale = rq.reclaim(self.db, now=1500 + rq.LEASE_SECONDS + 1)
        self.assertEqual(sorted(stale), sorted([job["topic"], other["topic"]]))
        retry = rq.claim(self.db, "w1", 1, now=10 ** 6)
        self.assertIsNotNone(retry, "an expired lease is reclaimable")
        self.assertEqual(rq.stats(self.db)["recovered"], 2)

    def test_repeated_crashes_are_bounded(self):
        rq.seed(self.db, self.snap, self.progress, self.slots)
        now = 1000
        for _ in range(rq.MAX_ATTEMPTS):
            job = rq.claim(self.db, "w0", 0, now=now)
            self.assertIsNotNone(job)
            rq.reclaim(self.db, now=now + rq.LEASE_SECONDS + 1)
            now = now + rq.LEASE_SECONDS + 2
        blocked = self.db.execute("SELECT state FROM topics WHERE topic=?", (job["topic"],)).fetchone()["state"]
        self.assertEqual(blocked, "error", "a repeatedly abandoned topic is recorded, not retried forever")
        self.assertGreater(rq.stats(self.db)["queued"], 0, "other topics keep flowing")

    def test_release_records_evidence_and_ends_the_round(self):
        rq.seed(self.db, self.snap, self.progress, self.slots)
        job = rq.claim(self.db, "w0", 0)
        rq.release(self.db, job["topic"], "w0", "committed", worker=0, commit="abc",
                   evidence={"math": "verified"}, variant_state="committed")
        row = [r for r in rq.rows(self.db) if r["topic"] == job["topic"]][0]
        self.assertEqual((row["state"], row["commit_sha"], row["lease_owner"]), ("committed", "abc", None))
        self.assertIn("verified", row["evidence"])
        self.assertEqual(rq.stats(self.db)["queued"], 4)

    def test_graceful_hold_does_not_consume_the_round(self):
        rq.seed(self.db, self.snap, self.progress, self.slots)
        job = rq.claim(self.db, "w0", 0)
        rq.hold(self.db, job["topic"], "w0", 0)
        self.assertEqual(rq.stats(self.db)["queued"], 5)
        self.assertEqual(rq.claim(self.db, "w1", 1)["topic"], job["topic"])

    def test_confirmed_git_commit_survives_process_death_before_release(self):
        rq.seed(self.db, self.snap, self.progress, self.slots)
        job = rq.claim(self.db, "old")
        for _ in range(2):
            rq.reconcile_commit(self.db, job["topic"], "abc", {"verification": "proof"})
        row = rq.rows(self.db, states=["committed"])[0]
        self.assertEqual((row["commit_sha"], row["attempts"], row["lease_owner"]), ("abc", 1, None))
        self.assertEqual(json.loads(row["evidence"])["verification"], "proof")
        self.assertEqual(rq.stats(self.db)["queued"], 4)
        with self.assertRaisesRegex(RuntimeError, "contradicts"):
            rq.reconcile_commit(self.db, job["topic"], "different", {})

    def test_worker_count_bound_is_enforced_in_python_api(self):
        with self.assertRaisesRegex(ValueError, "workers"):
            runner.run(limit=1, workers=3)

    def test_stale_owner_cannot_write_or_resurrect_an_expired_lease(self):
        rq.seed(self.db, self.snap, self.progress, self.slots)
        job = rq.claim(self.db, "old", now=10)
        timeout = 10 + rq.LEASE_SECONDS
        self.assertFalse(rq.beat(self.db, job["topic"], "old", now=timeout))
        rq.reclaim(self.db, now=timeout)
        rq.claim(self.db, "new", topics=[job["topic"]], now=timeout)
        with self.assertRaisesRegex(RuntimeError, "lease"):
            rq.release(self.db, job["topic"], "old", "committed", now=timeout)
        self.assertFalse(rq.hold(self.db, job["topic"], "old", now=timeout))
        self.assertTrue(rq.beat(self.db, job["topic"], "new", now=timeout+1))
        with self.assertRaisesRegex(ValueError, "leased"):
            rq.next_round(self.db, topics=["B"])

    def test_skipped_campaign_numbers_do_not_grant_extra_claims_or_crash_retries(self):
        rq.seed(self.db, self.snap, self.progress, self.slots)
        for topic in "ABCDE":
            rq.claim(self.db, "w", topics=[topic])
            rq.release(self.db, topic, "w", "blocked")
        for _ in range(3):
            rq.next_round(self.db, topics=["B"])
        current, _ = rq.next_round(self.db, states={"blocked"}, topics=["A", "C"])
        rq.claim(self.db, "w", topics=["A"])
        rq.release(self.db, "A", "w", "unchanged")
        self.assertIsNone(rq.claim(self.db, "w", topics=["A"]))
        self.assertEqual(rq.rows(self.db, states=["unchanged"])[0]["rounds"], current)
        now = 100
        for _ in range(rq.MAX_ATTEMPTS):
            self.assertEqual(rq.claim(self.db, "w", now=now)["topic"], "C")
            now += rq.LEASE_SECONDS + 1
            rq.reclaim(self.db, now=now)
        self.assertEqual(rq.rows(self.db, states=["error"])[0]["topic"], "C")
        self.assertEqual(rq.stats(self.db)["queued"], 0)

    def test_existing_queue_ignores_corrupt_legacy_progress_and_read_only_ledger(self):
        rq.seed(self.db, self.snap, self.progress, self.slots)
        (self.progress / "A.json").write_text("truncated")
        self.assertEqual(rq.seed(self.db, self.snap, self.progress, self.slots), 0)
        self.assertEqual(len(rq.recent_ledger(self.db)), 1)

    def test_next_round_scopes_and_resets_eligibility(self):
        rq.seed(self.db, self.snap, self.progress, self.slots, ["E"])
        for _ in range(5):
            job = rq.claim(self.db, "w0", 0)
            rq.release(self.db, job["topic"], "w0", "committed", worker=0, commit="c")
        self.assertEqual(rq.stats(self.db)["queued"], 0)
        campaign, selected = rq.next_round(self.db, tiers={1})
        self.assertEqual((campaign, selected), (2, 1))
        self.assertEqual(rq.stats(self.db)["queued"], 1)
        self.assertEqual(rq.claim(self.db, "w0", 0)["topic"], "E")
        with self.assertRaises(ValueError):
            rq.next_round(self.db, topics=["missing"])

    def test_new_round_closes_leftover_eligibility(self):
        snap = snapshot(self.root, ["A", "B", "C"])
        for topic in ("A", "B", "C"):
            self.legacy(topic, "partial")
        rq.seed(self.db, snap, self.progress, self.slots)
        for topic, outcome in (("A", "committed"), ("B", "committed"), ("C", "blocked")):
            job = rq.claim(self.db, "w0", 0)
            self.assertEqual(job["topic"], topic)
            rq.release(self.db, job["topic"], "w0", outcome, worker=0, commit="c")
        self.assertEqual(rq.stats(self.db)["queued"], 0)
        rq.next_round(self.db, tiers={1, 2, 3, 4, 5})          # interrupted round
        self.assertEqual(rq.stats(self.db)["queued"], 3)
        rq.next_round(self.db, states={"blocked"})              # narrower round closes the leftovers
        self.assertEqual(rq.claim(self.db, "w0", 0)["topic"], "C", "only the newly selected topic is claimable")
        self.assertIsNone(rq.claim(self.db, "w1", 1))

    def test_round_selection_uses_current_state_not_legacy_tier(self):
        snap = snapshot(self.root, ["A", "B"])
        self.legacy("A", "partial")
        self.legacy("B", "partial")
        rq.seed(self.db, snap, self.progress, self.slots)
        for _ in range(2):
            job = rq.claim(self.db, "w0", 0)
            rq.release(self.db, job["topic"], "w0", "committed", worker=0, commit="sha-" + job["topic"])
        self.assertEqual(rq.stats(self.db)["states"], {"committed": 2})
        with self.assertRaises(ValueError):
            rq.next_round(self.db, tiers={3}, states={"partial", "blocked"})
        self.assertIsNone(rq.claim(self.db, "w0", 0), "committed topics are not re-claimed by a held-only round")

    def test_round_by_state_repairs_only_held_topics(self):
        snap = snapshot(self.root, ["A", "B", "C"])
        self.legacy("A", "partial")
        self.legacy("B", "blocked")
        self.legacy("C", "pushed", commit="x")
        rq.seed(self.db, snap, self.progress, self.slots)
        outcomes = {"A": "partial", "B": "blocked", "C": "committed"}
        for _ in range(3):
            job = rq.claim(self.db, "w0", 0)
            rq.release(self.db, job["topic"], "w0", outcomes[job["topic"]], worker=0, commit="c")
        campaign, selected = rq.next_round(self.db, states={"partial", "blocked"})
        self.assertEqual((campaign, selected), (2, 2))
        claimed = sorted(rq.claim(self.db, "w%d" % i, i)["topic"] for i in range(2))
        self.assertEqual(claimed, ["A", "B"])
        self.assertIsNone(rq.claim(self.db, "w9", 1), "a committed topic stays out of the held round")

    def test_readonly_connection_never_creates_or_writes(self):
        rq.seed(self.db, self.snap, self.progress, self.slots)
        self.db.close()
        read = rq.readonly(self.root)
        self.assertEqual(rq.stats(read)["total"], 5)
        with self.assertRaises(sqlite3.OperationalError):
            read.execute("INSERT INTO meta(key,value) VALUES('x','y')")
        read.close()
        missing = Path(self.tmp.name) / "absent"
        with self.assertRaises(FileNotFoundError):
            rq.readonly(missing)
        self.assertFalse((missing / rq.DB_NAME).exists())
        self.db = rq.connect(self.root)

    def test_ledger_is_append_only(self):
        rq.seed(self.db, self.snap, self.progress, self.slots)
        job = rq.claim(self.db, "w0", 0)
        rq.release(self.db, job["topic"], "w0", "blocked", worker=0, reason="needs a figure redraw")
        kinds = [row["kind"] for row in rq.recent_ledger(self.db, 10)]
        self.assertEqual(kinds[:2], ["release", "claim"])
        self.assertEqual(rq.recent_ledger(self.db, 1)[0]["detail"][:24], '{"state": "blocked", "co')


class PageRewriteTests(unittest.TestCase):
    def decks(self):
        card = {"title": "旧标题", "layout": "concept", "purpose": "explain",
                "blocks": [{"title": "要点", "text": "原式 3x+2=8"}], "lead": "旧导语"}
        return {(lang, platform): {"cards": [json.loads(json.dumps(card))]}
                for lang in runner.LANGS for platform in ("xiaohongshu", "douyin", "wechat")}

    def test_page_rewrite_replaces_all_platforms_of_one_language(self):
        decks = self.decks()
        new = {"title": "新标题", "layout": "derivation", "purpose": "explain",
               "blocks": [{"title": "要点", "text": "原式 3x+2=8"}, {"title": "移项", "text": "3x=6"}],
               "lead": "新导语"}
        runner.apply_pages(decks, {"zh-CN.1": new})
        for (lang, _), deck in decks.items():
            if lang == "zh-CN":
                self.assertEqual(deck["cards"][0]["layout"], "derivation")
                self.assertEqual(len(deck["cards"][0]["blocks"]), 2)
            else:
                self.assertEqual(deck["cards"][0]["layout"], "concept")

    def test_page_rewrite_rejects_unknown_fields_and_bad_keys(self):
        decks = self.decks()
        for pages in ({"zh-CN.1": {"title": "x", "layout": "concept", "script": "<b>"}},
                      {"zh-CN.1": {"layout": "concept"}},
                      {"xx.1": {"title": "x", "layout": "concept"}},
                      {"zh-CN.9": {"title": "x", "layout": "concept"}},
                      {"zh-CN.1": {"title": "旧标题", "layout": "concept", "purpose": "explain",
                                   "blocks": [{"title": "要点", "text": "原式 3x+2=8"}], "lead": "旧导语"}}):
            with self.assertRaises(ValueError):
                runner.apply_pages(decks, pages)

    def test_bilingual_page_gate_rejects_divergent_numbers_and_layout(self):
        base = {(lang, "xiaohongshu"): {"cards": [
            {"title": "t", "layout": "concept", "purpose": "explain", "lead": "3x+2=8"} if lang == "zh-CN"
            else {"title": "t", "layout": "concept", "purpose": "explain", "lead": "Solve 3x+2=8"}]}
            for lang in runner.LANGS}
        with patch.object(runner, "originals", return_value=base):
            ok = {"pages": {"zh-CN.1": {"title": "t", "layout": "concept", "purpose": "explain",
                                        "lead": "3x+2=8，移项求解"}}, "changes": {}}
            plan = runner.filter_pages("X", json.loads(json.dumps(ok)))
            self.assertEqual(list(plan["pages"]), ["zh-CN.1"])
            bad = {"pages": {"zh-CN.1": {"title": "t", "layout": "derivation", "purpose": "explain",
                                         "lead": "3x+5=9"}}, "changes": {}}
            with self.assertRaises(ValueError):
                runner.filter_pages("X", bad)
            drift = {"pages": {"zh-CN.1": {"title": "t", "layout": "concept", "purpose": "explain",
                                           "lead": "3x+5=9"}}, "changes": {}}
            with self.assertRaisesRegex(ValueError, "no aligned page rewrites"):
                runner.filter_pages("X", drift)
            partial = {"pages": {"zh-CN.1": {"title": "t", "layout": "concept", "purpose": "explain",
                                              "lead": "3x+2=8"},
                                 "en.2": {"title": "t", "layout": "concept", "purpose": "explain",
                                          "lead": "3x+9=1"}},
                       "changes": {}}
            doubled = {(lang, "xiaohongshu"): {"cards": base[lang, "xiaohongshu"]["cards"] * 2}
                       for lang in runner.LANGS}
            with patch.object(runner, "originals", return_value=doubled):
                plan = runner.filter_pages("X", partial)
            self.assertEqual(plan["discarded"], ["en.2"], "only the divergent page is withdrawn")

    def test_controller_rejects_removed_push_flag(self):
        from contextlib import redirect_stderr
        from io import StringIO
        with patch.object(runner, "run") as run, redirect_stderr(StringIO()):
            for args in (["run", "--push"], ["run", "--all-existing", "--push"], ["status", "--push"]):
                with patch.object(sys, "argv", ["pi_repair.py", *args]), self.assertRaises(SystemExit):
                    runner.main()
            run.assert_not_called()


class ControllerTests(unittest.TestCase):
    def test_two_workers_one_serialized_commit_and_no_duplicate_claims(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            db = rq.connect(root)
            snap = snapshot(root, [f"T{i}" for i in range(6)])
            rq.seed(db, snap, root / "progress", runner.slots())
            active, commit_running, log = [0], [0], []
            lock = threading.Lock()
            peak = {"workers": 0, "commits": 0}

            def prepare(job, pilot_root=None, attempts=3):
                topic = job["topic"]
                with lock:
                    active[0] += 1
                    peak["workers"] = max(peak["workers"], active[0])
                    log.append(("prepare", topic))
                threading.Event().wait(0.02)
                with lock:
                    active[0] -= 1
                runner.event(topic, "ready", path="/tmp/%s/ready" % topic)
                return Path("/tmp/%s/ready" % topic)

            def publish(topic, ready):
                with lock:
                    commit_running[0] += 1
                    peak["commits"] = max(peak["commits"], commit_running[0])
                    log.append(("publish", topic))
                threading.Event().wait(0.02)
                with lock:
                    commit_running[0] -= 1
                runner.event(topic, "committed", commit="sha-" + topic)
                return "sha-" + topic

            started = threading.Event()
            with patch.object(runner, "STATE", root), patch.object(runner, "PROGRESS", root / "progress"), \
                    patch.object(runner, "SNAPSHOT", snap), patch.object(runner, "queue", return_value=[
                        {"topic": f"T{i}", "worker": i % 2, "priority": 0} for i in range(6)]), \
                    patch.object(runner, "check_scope"), patch.object(runner, "git", side_effect=fake_git), \
                    patch.object(runner, "prepare", side_effect=prepare), \
                    patch.object(runner, "publish", side_effect=publish), \
                    patch.object(runner, "capture", return_value={}), \
                    patch.object(runner, "open_queue", return_value=db), \
                    patch.object(runner, "recover", return_value=[]):
                started.set()
                runner.run(limit=6, workers=2)
            self.assertEqual(peak["workers"], 2, "exactly two topic workers run concurrently")
            self.assertEqual(peak["commits"], 1, "git commits are serialized")
            published = [t for kind, t in log if kind == "publish"]
            self.assertEqual(sorted(published), [f"T{i}" for i in range(6)])
            states = {r["topic"]: r["state"] for r in rq.rows(db)}
            self.assertEqual(set(states.values()), {"committed"})
            self.assertEqual(rq.stats(db)["queued"], 0)
            db.close()

    def test_worker_error_is_recorded_and_other_topics_continue(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            db = rq.connect(root)
            snap = snapshot(root, ["ok1", "bad", "ok2"])
            rq.seed(db, snap, root / "progress", runner.slots())
            seen = []

            def prepare(job, pilot_root=None, attempts=3):
                topic = job["topic"]
                seen.append(topic)
                if topic == "bad":
                    raise RuntimeError("staging exploded")
                runner.event(topic, "ready", path="/tmp/%s/ready" % topic)
                return Path("/tmp/%s/ready" % topic)

            with patch.object(runner, "STATE", root), patch.object(runner, "PROGRESS", root / "progress"), \
                    patch.object(runner, "SNAPSHOT", snap), patch.object(runner, "queue", return_value=[
                        {"topic": t, "worker": i % 2, "priority": 0} for i, t in enumerate(["ok1", "bad", "ok2"])]), \
                    patch.object(runner, "check_scope"), patch.object(runner, "git", side_effect=fake_git), \
                    patch.object(runner, "prepare", side_effect=prepare), \
                    patch.object(runner, "publish", side_effect=lambda t, r: runner.event(t, "committed", commit="c")), \
                    patch.object(runner, "capture", return_value={}), \
                    patch.object(runner, "open_queue", return_value=db), \
                    patch.object(runner, "recover", return_value=[]):
                runner.run(limit=3, workers=2)
            states = {r["topic"]: r["state"] for r in rq.rows(db)}
            self.assertEqual(states, {"ok1": "committed", "bad": "error", "ok2": "committed"})
            self.assertIn("staging exploded", (root / "errors.jsonl").read_text(encoding="utf-8"))
            db.close()

    def test_concurrent_human_commit_defers_instead_of_dropping_the_topic(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            db = rq.connect(root)
            snap = snapshot(root, ["D1"])
            rq.seed(db, snap, root / "progress", runner.slots())

            def prepare(job, pilot_root=None, attempts=3):
                runner.event(job["topic"], "ready", path="/tmp/%s/ready" % job["topic"])
                return Path("/tmp/%s/ready" % job["topic"])

            with patch.object(runner, "STATE", root), patch.object(runner, "PROGRESS", root / "progress"), \
                    patch.object(runner, "SNAPSHOT", snap), patch.object(runner, "queue", return_value=[
                        {"topic": "D1", "worker": 0, "priority": 0}]), \
                    patch.object(runner, "check_scope"), patch.object(runner, "git", side_effect=fake_git), \
                    patch.object(runner, "prepare", side_effect=prepare), \
                    patch.object(runner, "publish", side_effect=RuntimeError("expected clean main")), \
                    patch.object(runner, "capture", return_value={}), \
                    patch.object(runner, "open_queue", return_value=db), \
                    patch.object(runner, "recover", return_value=[]), \
                    patch.object(runner.time, "sleep"):
                runner.run(limit=1, workers=1)
            row = rq.rows(db)[0]
            self.assertEqual(row["state"], "pending", "a dirty checkout defers the topic instead of failing it")
            self.assertEqual(row["rounds"], 0, "the round is not consumed")
            self.assertEqual(rq.stats(db)["queued"], 1, "the topic stays claimable")
            db.close()

    def test_gc_keeps_referenced_and_recent_workspaces(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            old = root / "KEEP-aaaaaaaa"
            stale = root / "KEEP-bbbbbbbb"
            recent = root / "KEEP-cccccccc"
            for folder in (old, stale, recent):
                (folder / "ready").mkdir(parents=True)
                (folder / "before.json").write_text("{}")
            os_time = 10 ** 9
            for folder in (old, stale):
                for path in [folder, *folder.rglob("*")]:
                    path.touch()
                    __import__("os").utime(path, (os_time, os_time))
            (root / "progress").mkdir()
            (root / "progress" / "KEEP.json").write_text(json.dumps(
                dict(topic="KEEP", state="ready", path=str(old / "ready"))))
            with patch.object(runner, "STATE", root), patch.object(runner, "PROGRESS", root / "progress"), \
                    patch.object(runner, "queue", return_value=[
                        {"topic": "KEEP", "worker": 0, "priority": 0}]), \
                    patch.object(runner, "resumable", return_value=True):
                result = runner.prune_workspaces()
            self.assertEqual(result["removed"], 1)
            self.assertTrue(old.is_dir(), "a workspace a progress record still points at is kept")
            self.assertFalse(stale.is_dir(), "an abandoned workspace is removed")
            self.assertTrue(recent.is_dir(), "a recent workspace is never touched")

    def test_fatal_runtime_error_stops_the_controller_loudly(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            db = rq.connect(root)
            snap = snapshot(root, ["F1", "F2"])
            rq.seed(db, snap, root / "progress", runner.slots())

            def prepare(job, pilot_root=None, attempts=3):
                runner.event(job["topic"], "paused", error="Pi temporarily unavailable")
                raise RuntimeError("Pi temporarily unavailable; resume from checkpoint")

            with patch.object(runner, "STATE", root), patch.object(runner, "PROGRESS", root / "progress"), \
                    patch.object(runner, "SNAPSHOT", snap), patch.object(runner, "queue", return_value=[
                        {"topic": "F1", "worker": 0, "priority": 0},
                        {"topic": "F2", "worker": 1, "priority": 0}]), \
                    patch.object(runner, "check_scope"), patch.object(runner, "git", side_effect=fake_git), \
                    patch.object(runner, "prepare", side_effect=prepare), \
                    patch.object(runner, "publish"), \
                    patch.object(runner, "open_queue", return_value=db), \
                    patch.object(runner, "recover", return_value=[]):
                with self.assertRaises(RuntimeError):
                    runner.run(limit=2, workers=2)
            self.assertEqual(rq.stats(db)["leased"], 0, "no lease survives a fatal stop")
            self.assertEqual(rq.stats(db)["queued"], 2, "the round is not consumed by a runtime outage")
            db.close()

    def test_blocked_topic_keeps_its_reason_in_the_queue(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            db = rq.connect(root)
            snap = snapshot(root, ["B1"])
            rq.seed(db, snap, root / "progress", runner.slots())

            def prepare(job, pilot_root=None, attempts=3):
                runner.event(job["topic"], "blocked", error="reading card mismatch: zh-CN/douyin")
                return None

            with patch.object(runner, "STATE", root), patch.object(runner, "PROGRESS", root / "progress"), \
                    patch.object(runner, "SNAPSHOT", snap), patch.object(runner, "queue", return_value=[
                        {"topic": "B1", "worker": 0, "priority": 0}]), \
                    patch.object(runner, "check_scope"), patch.object(runner, "git", side_effect=fake_git), \
                    patch.object(runner, "prepare", side_effect=prepare), \
                    patch.object(runner, "publish"), patch.object(runner, "open_queue", return_value=db), \
                    patch.object(runner, "recover", return_value=[]):
                runner.run(limit=1, workers=1)
            row = rq.rows(db)[0]
            self.assertEqual(row["state"], "blocked")
            self.assertIn("reading card mismatch", row["reason"])
            db.close()

    def test_stop_file_ends_the_run_without_losing_claims(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            db = rq.connect(root)
            snap = snapshot(root, ["S1", "S2", "S3"])
            rq.seed(db, snap, root / "progress", runner.slots())

            def prepare(job, pilot_root=None, attempts=3):
                runner.event(job["topic"], "blocked", error="stop after this topic")
                return None

            with patch.object(runner, "STATE", root), patch.object(runner, "PROGRESS", root / "progress"), \
                    patch.object(runner, "SNAPSHOT", snap), patch.object(runner, "queue", return_value=[
                        {"topic": t, "worker": i % 2, "priority": 0} for i, t in enumerate(["S1", "S2", "S3"])]), \
                    patch.object(runner, "check_scope"), patch.object(runner, "git", side_effect=fake_git), \
                    patch.object(runner, "prepare", side_effect=prepare), \
                    patch.object(runner, "publish"), patch.object(runner, "open_queue", return_value=db), \
                    patch.object(runner, "recover", return_value=[]):
                (root / "STOP").touch()
                runner.run(limit=3, workers=2)
            self.assertEqual(rq.stats(db)["leased"], 0, "no topic stays leased after a graceful stop")
            self.assertIsNone(db.execute("SELECT 1 FROM topics WHERE lease_owner IS NOT NULL").fetchone())
            db.close()


class HealthTests(unittest.TestCase):
    def test_health_flags_a_silent_leased_queue(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            db = rq.connect(root)
            snap = snapshot(root, ["H1"])
            rq.seed(db, snap, root / "progress", runner.slots())
            rq.claim(db, "w0", 0, now=1000)
            db.execute("UPDATE topics SET heartbeat=? WHERE topic='H1'", (1000,))
            db.execute("UPDATE ledger SET ts=?", (1000,))
            with patch.object(runner, "STATE", root), patch.object(runner, "queue", return_value=[
                    {"topic": "H1", "worker": 0, "priority": 0}]), \
                    patch.object(runner, "queue_stats", return_value=rq.stats(db, now=1000 + 1500)):
                report = runner.health(now=1000 + 1500)
            self.assertFalse(report["healthy"])
            self.assertTrue(any("20 minutes" in reason for reason in report["reasons"]))
            self.assertEqual(report["stalled_leases"], 1)
            db.execute("UPDATE topics SET heartbeat=? WHERE topic='H1'", (1000 + 1500,))
            db.execute("UPDATE ledger SET ts=?", (1000 + 1500,))
            with patch.object(runner, "STATE", root), patch.object(runner, "queue", return_value=[
                    {"topic": "H1", "worker": 0, "priority": 0}]), \
                    patch.object(runner, "queue_stats", return_value=rq.stats(db, now=1000 + 1560)):
                self.assertTrue(runner.health(now=1000 + 1560)["healthy"])
            db.close()


class WatchdogTests(unittest.TestCase):
    def test_decision_matrix(self):
        import repair_watchdog as watchdog
        self.assertEqual(watchdog.decide({"queued": 5, "healthy": True}, True, True), "watch")
        self.assertEqual(watchdog.decide({"queued": 5, "healthy": False}, True, True), "alert")
        self.assertEqual(watchdog.decide({"queued": 5, "healthy": True}, False, False), "restart")
        self.assertEqual(watchdog.decide({"queued": 0, "healthy": True}, False, False), "drained")
        self.assertEqual(watchdog.decide({"queued": 5, "stop": True}, False, False), "stopped")
        self.assertEqual(watchdog.decide({"queued": 5, "healthy": True}, False, True), "watch",
                         "a live controller alone is enough")


if __name__ == "__main__":
    unittest.main()
