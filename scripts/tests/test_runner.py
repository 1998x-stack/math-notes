"""Regression tests for runtime config, content classification, sync and progress."""
import json, sys, tempfile, threading, time, unittest
from copy import deepcopy
from pathlib import Path
from unittest.mock import patch
from scripts import core, progress, queue_db, sync, usage
from scripts.bundle import derive
from scripts.pi_runtime import (Pi, classify_process_failure, credential_name, detect_auth,
                                detect_stderr_auth, parse_events)
from scripts.workflow import RenderFailure, feedback_from_exception, run_tool

def models(path, api_key="$IAUTO_API_KEY"):
    Path(path).write_text(json.dumps({"providers":{"iagent":{
        "apiKey":api_key,
        "models":[{"id":"iagent/standard","reasoning":True,"input":["text"],
                   "contextWindow":512000,"maxTokens":16384}]}}},ensure_ascii=False),encoding="utf-8")

def config(**kw):
    c=core.config(); c.update({"visual":"manual","model":"iagent/iagent/standard",
                               "credential_env":["IAUTO_API_KEY"],"max_output_tokens":32768})
    c.update(kw); return c

def event(stop="stop",usage=None):
    return {"type":"message_end","message":{"role":"assistant","provider":"iagent",
            "model":"iagent/standard","stopReason":stop,"usage":usage or {},
            "content":[{"type":"text","text":"{\"ok\":true}"}]}}

def mini_packet(key,root,source_hash="a"*64,fingerprint=None):
    editions=[]
    for language in ("zh-CN","en"):
        for platform in ("xiaohongshu","douyin","wechat"):
            variant={"xiaohongshu":"xhs","douyin":"douyin","wechat":"wechat"}[platform]+("-zh-cn" if language=="zh-CN" else "-en")
            editions.append({"variant":variant,"language":language,"platform":platform,
                             "dest":str(root/key/variant)})
    return {"topic":{"id":key},"topic_id":key,"key":key,"editions":editions,
            "routing":{"stage":"primary","mode":"student-feed","content_type":"notes"},
            "source_hash":source_hash,"skill_hash":"b"*64,"fingerprint":fingerprint or "c"*64}

def make_slot(dest,empty=False):
    dest.mkdir(parents=True,exist_ok=True)
    (dest/".gitkeep").write_text("")
    if empty: return
    for name in ("content.json","note.html","review.md","publication.json"):
        (dest/name).write_text(name)
    (dest/"png").mkdir(); (dest/"png/manifest.json").write_text("{}"); (dest/"png/card-01.png").write_bytes(b"png")

class RuntimeTests(unittest.TestCase):
    def test_credentials_and_model_with_slash(self):
        with tempfile.TemporaryDirectory() as d:
            m=Path(d)/"models.json"
            for key in ("IAUTO_API_KEY","$IAUTO_API_KEY","${IAUTO_API_KEY}"):
                with self.subTest(key=key):
                    models(m,key); pi=Pi(config(),m)
                    self.assertEqual(pi.provider,"iagent"); self.assertEqual(pi.model_id,"iagent/standard")
                    provider=pi.model_config["providers"]["iagent"]
                    self.assertEqual(provider["apiKey"],"${IAUTO_API_KEY}")
                    self.assertEqual(len(provider["models"]),1)
                    self.assertEqual(provider["models"][0]["id"],"iagent/standard")
                    self.assertEqual(provider["models"][0]["maxTokens"],32768)
                    self.assertEqual(provider["models"][0]["contextWindow"],512000)
            for bad in ("sk-literal-secret","$(cat key)","`cmd`","$OTHER_API_KEY","OTHER_API_KEY","${IAUTO_API_KEY} extra"):
                with self.subTest(bad=bad), self.assertRaises(core.Blocked):
                    models(m,bad); Pi(config(),m)
            self.assertEqual(credential_name("$IAUTO_API_KEY",["IAUTO_API_KEY"]),"IAUTO_API_KEY")

    def test_output_auth_and_content_classification(self):
        with self.assertRaises(core.LengthFailure) as raised:
            parse_events(json.dumps(event("length",{"input":1,"output":32768,"reasoning":300})),"iagent/iagent/standard")
        self.assertEqual(raised.exception.usage["output"],32768)
        with self.assertRaises(core.AuthFailure):
            parse_events(json.dumps({"type":"error","error":"HTTP 401 Unauthorized"}),"iagent/iagent/standard")
        with self.assertRaises(core.InfraFailure):
            parse_events(json.dumps({"type":"error","error":"connection reset"}),"iagent/iagent/standard")
        with self.assertRaises(core.ContentFailure):
            parse_events(json.dumps({"type":"message_end","message":{"role":"assistant","provider":"iagent",
                "model":"iagent/standard","stopReason":"stop","content":[{"type":"text","text":"not json"}]}}),"iagent/iagent/standard")
        self.assertTrue(detect_auth(json.dumps({"type":"error","error":"403 Forbidden"})))
        self.assertFalse(detect_auth(json.dumps({"type":"message_end","message":{"content":[{"type":"text","text":"403"}]}})))

    def test_bundle_mismatch_has_json_pointer_and_tokens(self):
        c=config(); p=core.plan(c,topic="PRI-G01-S1-C01-001")[0]
        base={"title":"Numbers","series":"Math","theme":"matcha","stage":"primary","mode":"student-feed",
              "content_type":"notes","platform":"xiaohongshu","language":"en","curriculum":"Grade 1",
              "cards":[{"layout":"cover","title":"1","purpose":"hook"}]}
        zh=deepcopy(base); zh.update(title="数字",series="数学",language="zh-CN",curriculum="一年级")
        with self.assertRaises(ValueError) as raised: derive({"zh-CN":zh,"en":base},p)
        text=str(raised.exception)
        diagnostics=json.loads(text.split("mismatch; ",1)[1])
        paths=[x["path"] for x in diagnostics["mismatches"]]
        self.assertIn("/curriculum",paths)
        item=next(x for x in diagnostics["mismatches"] if x["path"]=="/curriculum")
        self.assertEqual(item["expected"],[]); self.assertEqual(item["actual"],["1"])

    def test_communication_missing_keys_feedback(self):
        deck={"title":"Numbers","series":"Math","theme":"matcha","stage":"primary","mode":"student-feed",
              "content_type":"notes","platform":"xiaohongshu","language":"zh-CN","goal":"Count 1 and 2",
              "cards":[{"title":"1","layout":"concept","purpose":"hook"},
                       {"title":"2","layout":"concept","purpose":"recap","cue":"Next","takeaway":"Two"}]}
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/"content.json"; path.write_text(json.dumps(deck,ensure_ascii=False),encoding="utf-8")
            with self.assertRaises(RenderFailure) as raised:
                run_tool([sys.executable,str(core.SKILL/"scripts/communication.py"),str(path)],30)
        self.assertIsInstance(raised.exception.details,dict)
        self.assertTrue(any("cover requires audience/level context" in x for x in raised.exception.details["errors"]))
        feedback=feedback_from_exception(raised.exception)
        self.assertEqual(feedback["gate"],"render")
        self.assertIn("eyebrow",feedback["missing_fields"]); self.assertIn("lead",feedback["missing_fields"])

class SyncProgressTests(unittest.TestCase):
    def test_sync_reuses_completed_and_refreshes_empty_failed(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d); state=root/"state"; state.mkdir()
            db=queue_db.connect(root/"q.db")
            packets={k:mini_packet(k,root/"slots") for k in ("A","B","C","D","E")}
            # A: completed, seal matches, source changed -> reused and flagged.
            for ep in core.edition_packets(packets["A"]): make_slot(Path(ep["dest"]))
            sealA={ep["variant"]:core.inventory(ep["dest"],ignore_gitkeep=True) for ep in core.edition_packets(packets["A"])}
            (state/"work"/"A"/("1"*64)).mkdir(parents=True); core.atomic_json(state/"work"/"A"/("1"*64)/"seal.json",sealA)
            oldA=deepcopy(packets["A"]); oldA["source_hash"]="0"*64; oldA["fingerprint"]="1"*64
            # B: blocked, all slots empty, old checkpoint -> refreshed.
            for ep in core.edition_packets(packets["B"]): make_slot(Path(ep["dest"]),empty=True)
            (state/"work"/"B"/("2"*64)).mkdir(parents=True); (state/"work"/"B"/("2"*64)/"checkpoint.json").write_text("{}")
            oldB=deepcopy(packets["B"]); oldB["fingerprint"]="2"*64
            # C: completed but actual slot differs from seal -> blocked.
            for ep in core.edition_packets(packets["C"]): make_slot(Path(ep["dest"]))
            sealC={ep["variant"]:{"content.json":"d"*64} for ep in core.edition_packets(packets["C"])}
            (state/"work"/"C"/("3"*64)).mkdir(parents=True); core.atomic_json(state/"work"/"C"/("3"*64)/"seal.json",sealC)
            oldC=deepcopy(packets["C"]); oldC["fingerprint"]="3"*64
            rows=[("A",oldA,"MANUAL_REVIEW","1"*64),("B",oldB,"BLOCKED","2"*64),("C",oldC,"VERIFIED","3"*64)]
            for n,(key,packet,status,fp) in enumerate(rows):
                db.execute("INSERT INTO jobs VALUES(?,?,?,?,?,?,?,?)",(key,core.canonical(packet),fp,status,1,n,0.0,"old"))
            # D: unknown existing assets, no job -> protected blocked. E: empty, no job -> pending.
            for ep in core.edition_packets(packets["D"]): make_slot(Path(ep["dest"]))
            for ep in core.edition_packets(packets["E"]): make_slot(Path(ep["dest"]),empty=True)
            db.commit()
            guard=lambda ep:Path(ep["dest"])
            with patch("scripts.sync.STATE",state), patch("scripts.sync.guard_dest",side_effect=guard):
                report=sync.reconcile(db,list(packets.values()),refresh=True)
            self.assertEqual(report["reused"],["A"]); self.assertEqual(report["source_changed"],["A"]); self.assertIn("B",report["refreshed"])
            self.assertTrue(any(x["key"]=="C" for x in report["blocked"])); self.assertTrue(any(x["key"]=="D" for x in report["blocked"]))
            got={r["key"]:dict(r) for r in db.execute("SELECT * FROM jobs")}
            self.assertEqual(got["A"]["status"],"MANUAL_REVIEW"); self.assertEqual(got["A"]["fingerprint"],"1"*64)
            self.assertEqual(got["B"]["status"],"PENDING"); self.assertEqual(got["B"]["fingerprint"],packets["B"]["fingerprint"])
            self.assertEqual(got["C"]["status"],"BLOCKED"); self.assertIn("seal",got["C"]["error"])
            self.assertEqual(got["D"]["status"],"BLOCKED"); self.assertEqual(got["E"]["status"],"PENDING")
            archived=list((state/"archive"/"sync").glob("B-*")); self.assertTrue(archived)
            self.assertTrue(any((p/"job.json").is_file() and (p/"note.json").is_file() for p in archived))
            self.assertEqual(core.read(state/"work"/"B"/("2"*64)/"checkpoint.json"),{})
            self.assertTrue(list((state/"sync"/"source-changed").glob("A.json")))
            db.close()

    def test_sync_idempotent_preserves_same_fingerprint_jobs(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d); state=root/"state"; state.mkdir()
            db=queue_db.connect(root/"q.db")
            A=mini_packet("A",root/"slots",fingerprint="a"*64)
            B=mini_packet("B",root/"slots",fingerprint="b"*64)
            for ep in core.edition_packets(A): make_slot(Path(ep["dest"]),empty=True)
            for ep in core.edition_packets(B): make_slot(Path(ep["dest"]),empty=True)
            workA=state/"work"/"A"/A["fingerprint"]; workA.mkdir(parents=True)
            (workA/"checkpoint.json").write_text("{}")
            workB=state/"work"/"B"/B["fingerprint"]; workB.mkdir(parents=True)
            (workB/"checkpoint.json").write_text("{}")
            db.execute("INSERT INTO jobs VALUES(?,?,?,?,?,?,?,?)",
                       ("A",core.canonical(A),A["fingerprint"],"FAILED",4,0,0.0,"terminal failure"))
            db.execute("INSERT INTO jobs VALUES(?,?,?,?,?,?,?,?)",
                       ("B",core.canonical(B),B["fingerprint"],"PENDING",2,1,0.0,None))
            db.commit()
            guard=lambda ep:Path(ep["dest"])
            with patch("scripts.sync.STATE",state), patch("scripts.sync.guard_dest",side_effect=guard):
                for _ in range(2):
                    report=sync.reconcile(db,[A,B],refresh=True)
                    self.assertEqual(report["refreshed"],[])
                    self.assertEqual(report["added"],[])
                    self.assertEqual(report["blocked"],[])
            got={r["key"]:dict(r) for r in db.execute("SELECT * FROM jobs")}
            self.assertEqual((got["A"]["status"],got["A"]["attempts"]),("FAILED",4))
            self.assertEqual((got["B"]["status"],got["B"]["attempts"]),("PENDING",2))
            self.assertEqual((workA/"checkpoint.json").read_text(),"{}")
            self.assertEqual((workB/"checkpoint.json").read_text(),"{}")
            self.assertFalse((state/"archive"/"sync").exists())
            db.close()

    def test_sync_same_fingerprint_partial_promotion_preserved(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d); state=root/"state"; state.mkdir()
            db=queue_db.connect(root/"q.db")
            p=mini_packet("A",root/"slots",fingerprint="a"*64)
            # Non-empty slots are expected during a partial promotion; same fingerprint
            # must not be mistaken for protected unknown assets.
            for ep in core.edition_packets(p): make_slot(Path(ep["dest"]))
            work=state/"work"/"A"/p["fingerprint"]; work.mkdir(parents=True)
            core.atomic_json(work/"seal.json",{"fixture":"sealed"})
            (work/"checkpoint.json").write_text("{}")
            db.execute("INSERT INTO jobs VALUES(?,?,?,?,?,?,?,?)",
                       ("A",core.canonical(p),p["fingerprint"],"PROMOTING",1,0,0.0,None))
            db.commit()
            with patch("scripts.sync.STATE",state):
                report=sync.reconcile(db,[p],refresh=True)
            self.assertEqual(report["blocked"],[])
            self.assertEqual(db.execute("SELECT status FROM jobs WHERE key='A'").fetchone()[0],"PROMOTING")
            queue_db.recover(db)
            self.assertEqual(db.execute("SELECT status FROM jobs WHERE key='A'").fetchone()[0],"PENDING")
            self.assertTrue((work/"seal.json").is_file())
            self.assertTrue((work/"checkpoint.json").is_file())
            db.close()

    def test_no_sync_verifies_completed_and_protects_tampering(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d); state=root/"state"; state.mkdir()
            db=queue_db.connect(root/"q.db")
            A=mini_packet("A",root/"slots",source_hash="1"*64,fingerprint="a"*64)
            B=mini_packet("B",root/"slots",fingerprint="b"*64)
            for ep in core.edition_packets(A): make_slot(Path(ep["dest"]))
            for ep in core.edition_packets(B): make_slot(Path(ep["dest"]))
            oldA=deepcopy(A); oldA["source_hash"]="0"*64; oldA["fingerprint"]="1"*64
            sealA={ep["variant"]:core.inventory(ep["dest"],ignore_gitkeep=True) for ep in core.edition_packets(oldA)}
            (state/"work"/"A"/oldA["fingerprint"]).mkdir(parents=True)
            core.atomic_json(state/"work"/"A"/oldA["fingerprint"]/"seal.json",sealA)
            # B has a completed seal that no longer matches the actual slot.
            sealB={ep["variant"]:{"content.json":"d"*64} for ep in core.edition_packets(B)}
            (state/"work"/"B"/B["fingerprint"]).mkdir(parents=True)
            core.atomic_json(state/"work"/"B"/B["fingerprint"]/"seal.json",sealB)
            db.execute("INSERT INTO jobs VALUES(?,?,?,?,?,?,?,?)",
                       ("A",core.canonical(oldA),oldA["fingerprint"],"MANUAL_REVIEW",0,0,0.0,None))
            db.execute("INSERT INTO jobs VALUES(?,?,?,?,?,?,?,?)",
                       ("B",core.canonical(B),B["fingerprint"],"VERIFIED",0,1,0.0,None))
            db.commit()
            guard=lambda ep:Path(ep["dest"])
            with patch("scripts.sync.STATE",state), patch("scripts.sync.guard_dest",side_effect=guard):
                report=sync.reconcile(db,[A,B],refresh=False)
            self.assertEqual(report["reused"],["A"])
            self.assertEqual(report["source_changed"],["A"])
            self.assertTrue(any(x["key"]=="B" for x in report["blocked"]))
            got={r["key"]:dict(r) for r in db.execute("SELECT * FROM jobs")}
            self.assertEqual(got["A"]["status"],"MANUAL_REVIEW")
            self.assertEqual(got["B"]["status"],"BLOCKED")
            self.assertIn("seal",got["B"]["error"])
            db.close()

    def test_no_sync_rejects_changed_unpromoted_without_refresh(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d); state=root/"state"; state.mkdir()
            db=queue_db.connect(root/"q.db")
            p=mini_packet("A",root/"slots",fingerprint="a"*64)
            old=deepcopy(p); old["fingerprint"]="b"*64
            for ep in core.edition_packets(p): make_slot(Path(ep["dest"]),empty=True)
            work=state/"work"/"A"/old["fingerprint"]; work.mkdir(parents=True)
            (work/"checkpoint.json").write_text("{}")
            db.execute("INSERT INTO jobs VALUES(?,?,?,?,?,?,?,?)",
                       ("A",core.canonical(old),old["fingerprint"],"PENDING",2,0,0.0,None))
            db.commit()
            with patch("scripts.sync.STATE",state):
                with self.assertRaises(ValueError): sync.reconcile(db,[p],refresh=False)
            got=dict(db.execute("SELECT * FROM jobs WHERE key='A'").fetchone())
            self.assertEqual((got["fingerprint"],got["status"],got["attempts"]),(old["fingerprint"],"PENDING",2))
            self.assertTrue((work/"checkpoint.json").is_file())
            self.assertFalse((state/"archive").exists())
            db.close()

    def test_progress_monitor_tracks_live_phases_and_stale_status(self):
        from scripts.cli import RunState
        with tempfile.TemporaryDirectory() as d:
            root=Path(d); state=root/"state"; state.mkdir()
            path=root/"q.db"; db=queue_db.connect(path)
            db.execute("INSERT INTO jobs VALUES(?,?,?,?,?,?,?,?)",
                       ("A",json.dumps({"key":"A"}),"f"*64,"PENDING",0,0,0.0,None))
            db.commit()
            stop=threading.Event(); run=RunState(["A"],started_at="start")
            def wait_for(status):
                deadline=time.time()+3
                while time.time()<deadline:
                    p=state/"progress.json"
                    if p.is_file():
                        data=json.loads(p.read_text())
                        if data["status_counts"].get(status): return data
                    time.sleep(.01)
                self.fail("progress monitor did not record "+status)
            with patch("scripts.progress.STATE",state):
                run.update(db)
                monitor=progress.ProgressMonitor(run,stop,lambda:queue_db.connect(path),interval=.02).start()
                queue_db.update(db,"A","GENERATING")
                wait_for("GENERATING")
                queue_db.update(db,"A","REVIEWING")
                reviewed=wait_for("REVIEWING")
                self.assertTrue(monitor.stop())
                self.assertFalse(monitor.thread.is_alive())
                self.assertIsNone(monitor.error)
                self.assertEqual(reviewed["active_topics"],[{"key":"A","status":"REVIEWING"}])
                # A later live phase makes the saved snapshot visibly stale.
                queue_db.update(db,"A","RENDERING")
                view=progress.status_view(db,progress.load())
                self.assertTrue(view["stale"])
                self.assertIn("RENDERING",view["live"]["status_counts"])
            db.close()

    def test_progress_monitor_error_sets_fatal_and_stops(self):
        from scripts.cli import RunState
        def broken():
            raise OSError("fixture monitor failure")
        stop=threading.Event(); run=RunState(["A"])
        monitor=progress.ProgressMonitor(run,stop,broken,interval=.01).start()
        deadline=time.time()+3
        while time.time()<deadline and monitor.error is None: time.sleep(.01)
        self.assertTrue(monitor.stop())
        self.assertTrue(stop.is_set())
        self.assertIn("progress monitor failure",run.fatal)

    def test_plain_stderr_auth_classification(self):
        self.assertTrue(detect_stderr_auth("401 Unauthorized"))
        self.assertTrue(detect_stderr_auth("HTTP/1.1 403 Forbidden"))
        self.assertFalse(detect_stderr_auth("connection reset by peer"))
        with self.assertRaises(core.AuthFailure) as raised:
            classify_process_failure("", "401 Unauthorized token=super-secret", 1)
        self.assertNotIn("super-secret",str(raised.exception))
        self.assertNotIn("Unauthorized token",str(raised.exception))
        with self.assertRaises(core.InfraFailure) as raised:
            classify_process_failure("", "connection reset token=super-secret", 2)
        self.assertNotIn("super-secret",str(raised.exception))
        # Model content is not an error channel and must not be classified from text.
        self.assertFalse(detect_auth(json.dumps({"type":"message_end","message":{"content":[{"type":"text","text":"401 Unauthorized"}]}})))

    def test_enqueue_skips_completed_but_rejects_changed_unpromoted(self):
        with tempfile.TemporaryDirectory() as d:
            db=queue_db.connect(Path(d)/"q.db")
            done={"key":"A","fingerprint":"a"*64}; pending={"key":"B","fingerprint":"b"*64}
            db.execute("INSERT INTO jobs VALUES(?,?,?,?,?,?,?,?)",("A",core.canonical(done),"c"*64,"MANUAL_REVIEW",0,0,0.0,None))
            db.execute("INSERT INTO jobs VALUES(?,?,?,?,?,?,?,?)",("B",core.canonical(pending),"d"*64,"FAILED",1,1,0.0,"old"))
            db.commit()
            queue_db.enqueue(db,[{"key":"A","fingerprint":"e"*64}])
            self.assertEqual(db.execute("SELECT status FROM jobs WHERE key='A'").fetchone()[0],"MANUAL_REVIEW")
            with self.assertRaises(ValueError): queue_db.enqueue(db,[{"key":"B","fingerprint":"f"*64}])
            db.close()

    def test_progress_report_and_usage_ledger(self):
        with tempfile.TemporaryDirectory() as d:
            state=Path(d); db=queue_db.connect(state/"q.db")
            for n,(key,status,error) in enumerate([("A","VERIFIED",None),("B","BLOCKED","safe reason"),("C","PENDING",None)]):
                db.execute("INSERT INTO jobs VALUES(?,?,?,?,?,?,?,?)",(key,json.dumps({"key":key}),"f"*64,status,0,n,0.0,error))
            db.commit()
            usage.record(key="A",role="generate",outcome="completed",call_id="x",usage={"input":5,"output":7,"thinking":"secret"},path=state/"usage-events.jsonl")
            with patch("scripts.progress.STATE",state), patch("scripts.usage.STATE",state):
                data=progress.snapshot(db,["A","B","C"],reused=["A"],started_at="start")
                self.assertEqual(data["total_selected"],3); self.assertEqual(data["reused_count"],1)
                self.assertEqual(data["status_counts"],{"BLOCKED":1,"PENDING":1,"VERIFIED":1})
                self.assertFalse(data["all_completed"]); self.assertFalse(data["drained"])
                self.assertEqual(data["calls"]["usage"]["output"],7); self.assertNotIn("thinking",json.dumps(data["calls"]))
                self.assertEqual(data["errors"][0]["error"],"safe reason")
                for key in ("B","C"): db.execute("UPDATE jobs SET status='VERIFIED',error=NULL WHERE key=?",(key,))
                db.commit()
                final=progress.write_report(db,["A","B","C"],reused=["A"],started_at="start",finished=True)
                self.assertTrue(final["all_completed"]); self.assertTrue(final["drained"]); self.assertTrue(final["finished"])
                self.assertTrue((state/"progress.json").is_file()); self.assertTrue((state/"run-report.json").is_file())
            db.close()

if __name__=="__main__": unittest.main()
