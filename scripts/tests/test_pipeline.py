import json, tempfile, unittest, concurrent.futures
from copy import deepcopy
from pathlib import Path
from unittest.mock import patch
from scripts import core, queue_db, sync
from scripts.bundle import derive, structural, math_signature, numeric_tokens
from scripts.pi_runtime import parse_events
from scripts.workflow import check_review, execute, check_platform_bodies

def sample():
    base={"title":"Numbers 1 and 2","series":"Mathematics","theme":"matcha",
          "stage":"primary","mode":"editorial","content_type":"notes",
          "platform":"xiaohongshu","language":"en",
          "cards":[{"layout":"concept","title":"1 and 2","purpose":"explain",
                    "formula":"<math><mn>1</mn><mo>+</mo><mn>1</mn><mo>=</mo><mn>2</mn></math>",
                    "blocks":[{"title":"Example","text":"Count 1 and 2.","tone":"accent"}]}]}
    zh=deepcopy(base); zh.update(title="数字 1 和 2",series="数学",language="zh-CN")
    zh["cards"][0]["title"]="1 和 2"
    zh["cards"][0]["blocks"][0].update(title="示例",text="数 1 和 2。")
    return {"zh-CN":zh,"en":base}

def packet():
    c=core.config(); c["mode"]="editorial"
    return core.plan(c,topic="PRI-G01-S1-C01-001")[0]

def dummy_artifacts(ready, p):
    for e in core.edition_packets(p):
        out=ready/e["variant"];(out/"png").mkdir(parents=True)
        for n in ["content.json","note.html","review.md","publication.json","png/manifest.json","png/card-01.png"]:
            (out/n).write_text(e["variant"]+n)

class Tests(unittest.TestCase):
    def test_catalog(self):
        c=core.config(); p=core.plan(c,topic="PRI-G01-S1-C01-001")[0]
        self.assertEqual(p["routing"]["stage"],"primary")
        self.assertEqual(p["key"],"PRI-G01-S1-C01-001")
        self.assertEqual(len(p["editions"]),6)
        self.assertEqual(len({e["dest"] for e in p["editions"]}),6)
        for e in core.edition_packets(p): self.assertTrue(core.guard_dest(e).is_dir())
        self.assertTrue(all(x["routing"]["stage"]=="a-level" for x in core.plan(c) if x["topic"]["kind"]=="a_level"))
    def test_bundle(self):
        p=packet(); b=sample(); decks=derive(b,p)
        self.assertEqual(len(decks),6)
        for lang in ("zh-CN","en"):
            same=[d for d in decks.values() if d["language"]==lang]
            self.assertEqual({d["platform"] for d in same},{"xiaohongshu","douyin","wechat"})
            self.assertEqual(len({core.canonical({k:v for k,v in d.items() if k!="platform"}) for d in same}),1)
        for field,value in [("theme","academic"),("layout","summary"),("formula","<math><mn>3</mn></math>")]:
            bad=deepcopy(b)
            if field=="theme": bad["en"][field]=value
            else: bad["en"]["cards"][0][field]=value
            with self.subTest(field=field), self.assertRaises(ValueError): derive(bad,p)
        bad=deepcopy(b);bad["en"]["cards"][0]["blocks"][0]["text"]="Count 1 and 3."
        with self.assertRaises(ValueError): derive(bad,p)
    def test_mathml(self):
        self.assertEqual(math_signature("<math><mtext>当 2</mtext><mi>x</mi></math>"),
                         math_signature("<math><mtext>when 2</mtext><mi>x</mi></math>"))
        self.assertNotEqual(math_signature("<math><mi>x</mi></math>"),math_signature("<math><mi>y</mi></math>"))
        self.assertNotEqual(numeric_tokens("−2"),numeric_tokens("2"))
        self.assertEqual(numeric_tokens("１２ ≥ −３"),numeric_tokens("12 ≥ -3"))
    def test_queue(self):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/"q.db";c=queue_db.connect(path)
            p={"key":"a","fingerprint":"f"}
            queue_db.enqueue(c,[p,p])
            def claim():
                conn=queue_db.connect(path)
                try: return queue_db.claim(conn,{"a"})
                finally: conn.close()
            with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
                result=list(pool.map(lambda _:claim(),range(2)))
            self.assertEqual(sum(x is not None for x in result),1)
            queue_db.recover(c)
            self.assertEqual(queue_db.claim(c,{"a"})["attempts"],1)
            with self.assertRaises(ValueError): queue_db.enqueue(c,[{"key":"a","fingerprint":"changed"}])
            c.close()
    def test_json_events(self):
        event={"type":"message_end","message":{"role":"assistant","provider":"iagent","model":"iagent/standard","stopReason":"stop","content":[{"type":"thinking","thinking":"ignore"},{"type":"text","text":"{\"ok\":true}"}]}}
        self.assertEqual(parse_events(json.dumps(event),"iagent/iagent/standard")[0],{"ok":True})
        with self.assertRaises(core.UnsafeRuntime): parse_events(json.dumps(event),"other/model")
        event["message"]["stopReason"]="length"
        event["message"]["usage"]={"input":10,"output":32768,"reasoning":200}
        with self.assertRaises(core.LengthFailure) as raised: parse_events(json.dumps(event))
        self.assertEqual(raised.exception.usage["output"],32768)
    def test_review_fail_closed(self):
        with self.assertRaises(core.Retryable): check_review({"verdict":"pass","issues":[],"evidence":[]},2)
        with self.assertRaises(core.Blocked): check_review({"verdict":"pass","issues":[],"evidence":["checked"],"seen_pages":[1]},2,True)
    def test_bundle_preflight_and_resume(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d); ready=root/"ready"; p=packet()
            dummy_artifacts(ready,p)
            dests={}
            for e in p["editions"]:
                dests[e["variant"]]=root/"dest"/e["variant"]
                dests[e["variant"]].mkdir(parents=True)
            last=dests[p["editions"][-1]["variant"]]
            (last/"content.json").write_text("conflict")
            with patch("scripts.core.guard_dest",side_effect=lambda e:dests[e["variant"]]):
                with self.assertRaises(core.Blocked): core.promote_bundle(p,ready)
                self.assertEqual(list(dests[p["editions"][0]["variant"]].iterdir()),[])
                (last/"content.json").unlink()
                # Simulate an interruption after one artifact has been copied.
                real=core.copy_missing; calls=0
                def interrupted(*args):
                    nonlocal calls
                    calls+=1
                    if calls==2: raise OSError("simulated power loss")
                    return real(*args)
                with patch("scripts.core.copy_missing",side_effect=interrupted):
                    with self.assertRaises(OSError): core.promote_bundle(p,ready)
                self.assertFalse(any((d/"publication.json").exists() for d in dests.values()))
                core.promote_bundle(p,ready)
                core.promote_bundle(p,ready)
                self.assertTrue(all((d/"publication.json").is_file() for d in dests.values()))
                (last/"content.json").write_text("changed")
                with self.assertRaises(core.Blocked): core.promote_bundle(p,ready)
    def test_artifact_escape(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d);(p/"unexpected").touch()
            with self.assertRaises(core.Blocked): core.inventory(p)
            (p/"unexpected").unlink();(p/"content.json").symlink_to("/etc/passwd")
            with self.assertRaises(core.Blocked): core.inventory(p)

    def test_full_loop_with_fake_pi_and_renderer(self):
        """No live model/Skill claims; run actual state machine against fixtures."""
        from PIL import Image
        class FakePi:
            identity={"fixture":"fake Pi; no API"}
            def __init__(self): self.roles=[]
            def call(self,role,payload,logdir,images=()):
                self.roles.append(role)
                if role=="generate":
                    b=sample()
                    if self.roles.count(role)==1:
                        b["en"]["theme"]="academic" # mismatch must repair both decks
                    return b
                if role=="review_math":
                    return {"verdict":"pass","checked_languages":["zh-CN","en"],"checked_pages":[1],
                            "issues":[],"evidence":["fixture math review"]}
                return {"verdict":"pass","edition":payload["edition"],"seen_pages":[payload["page"]],
                        "cross_edition_consistency":"pass" if len(images)==3 else "not_applicable",
                        "issues":[],"evidence":["fixture visual review"]}
        def fake_render(deck,ep,out,c):
            import shutil
            if out.exists(): shutil.rmtree(out)
            (out/"png").mkdir(parents=True)
            core.atomic_json(out/"content.json",deck)
            (out/"note.html").write_text('<article data-platform="'+deck["platform"]+'"><h1>'+deck["title"]+'</h1><footer>'+deck["platform"]+'</footer></article>',encoding="utf-8")
            img=out/"png/card-01.png"
            Image.new("RGB",(1080,1440),"white").save(img)
            core.atomic_json(out/"png/manifest.json",{"status":"PASS","source":"note.html","scale":1,
                "width":1080,"height":1440,"pages":[{"page":1,"errors":[]}],
                "files":[{"name":img.name,"sha256":core.sha(img)}]})
            return [img]
        with tempfile.TemporaryDirectory() as d:
            root=Path(d); c=core.config(); c.update(mode="editorial",scale=1,visual="agent")
            p=core.plan(c,topic="PRI-G01-S1-C01-001")[0]
            dests={e["variant"]:root/"dest"/e["variant"] for e in p["editions"]}
            for x in dests.values(): x.mkdir(parents=True)
            conn=queue_db.connect(root/"q.db");queue_db.enqueue(conn,[p])
            pi=FakePi()
            try:
                with patch("scripts.workflow.STATE",root/"state"), patch("scripts.workflow.guard_dest",side_effect=lambda e:dests[e["variant"]]), patch("scripts.core.guard_dest",side_effect=lambda e:dests[e["variant"]]), patch("scripts.workflow.render",side_effect=fake_render):
                    self.assertEqual(execute(conn,p,c,pi),"VERIFIED")
                    self.assertEqual(pi.roles.count("generate"),2)
                    self.assertEqual(pi.roles.count("review_math"),1)
                    self.assertEqual(pi.roles.count("review_visual"),6)
                    for x in dests.values():
                        pub=core.read(x/"publication.json")
                        self.assertEqual(pub["status"],"reviewing")
                        self.assertEqual(pub["review"]["math"],"pending")
                    roles=list(pi.roles)
                    self.assertEqual(execute(conn,p,c,pi),"VERIFIED")
                    self.assertEqual(pi.roles,roles)
                    # Same-fingerprint sync must preserve a partial sealed promotion and let
                    # execute's normal seal resume complete it, not block unknown assets.
                    last=dests[p["editions"][-1]["variant"]]
                    (last/"publication.json").unlink()
                    queue_db.update(conn,p["key"],"PROMOTING")
                    with patch("scripts.sync.STATE",root/"state"):
                        report=sync.reconcile(conn,[p],refresh=True)
                    self.assertEqual(report["blocked"],[])
                    self.assertEqual(conn.execute("SELECT status FROM jobs WHERE key=?",(p["key"],)).fetchone()[0],"PROMOTING")
                    queue_db.recover(conn)
                    self.assertEqual(execute(conn,p,c,pi),"VERIFIED")
                    self.assertTrue((last/"publication.json").is_file())
                    self.assertEqual(pi.roles,roles)
            finally: conn.close()

if __name__=="__main__": unittest.main()
