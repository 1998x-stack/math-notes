import json, tempfile, unittest
from pathlib import Path
from unittest.mock import patch
from scripts import core, queue_db
from scripts.pi_runtime import parse_events
from scripts.workflow import check_review

class Tests(unittest.TestCase):
    def test_catalog(self):
        c=core.config()
        p=core.plan(c,topic="PRI-G01-S1-C01-001")[0]
        self.assertEqual(p["routing"]["stage"],"primary")
        self.assertEqual(p["key"],"PRI-G01-S1-C01-001:xhs-zh-cn")
        self.assertTrue(core.guard_dest(p).is_dir())
        self.assertEqual(len(core.plan(c,topic=p["topic_id"],all_editions=True)),6)
        self.assertTrue(all(x["routing"]["stage"]=="a-level" for x in core.plan(c) if x["topic"]["kind"]=="a_level"))
    def test_queue(self):
        with tempfile.TemporaryDirectory() as d:
            c=queue_db.connect(Path(d)/"q.db")
            p={"key":"a","fingerprint":"f"}
            queue_db.enqueue(c,[p,p])
            self.assertEqual(queue_db.claim(c,{"a"})["key"],"a")
            self.assertIsNone(queue_db.claim(c,{"a"}))
            queue_db.recover(c)
            self.assertEqual(queue_db.claim(c,{"a"})["attempts"],1)
            with self.assertRaises(ValueError): queue_db.enqueue(c,[{"key":"a","fingerprint":"changed"}])
            c.close()
    def test_json_events(self):
        event={"type":"message_end","message":{"role":"assistant","stopReason":"stop","content":[{"type":"thinking","thinking":"ignore"},{"type":"text","text":"{\"ok\":true}"}]}}
        self.assertEqual(parse_events(json.dumps(event))[0],{"ok":True})
        event["message"]["stopReason"]="length"
        with self.assertRaises(core.Retryable): parse_events(json.dumps(event))
    def test_review_fail_closed(self):
        with self.assertRaises(core.Retryable): check_review({"verdict":"pass","issues":[],"evidence":[]},2)
        with self.assertRaises(core.Blocked): check_review({"verdict":"pass","issues":[],"evidence":["checked"],"seen_pages":[1]},2,True)
    def test_promotion_and_no_overwrite(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d); src=root/"src"; dst=root/"dst"
            src.mkdir();dst.mkdir();(src/"png").mkdir()
            for n in ["content.json","note.html","review.md","publication.json","png/manifest.json","png/card-01.png"]:
                (src/n).write_text(n)
            (dst/".gitkeep").touch()
            with patch("scripts.core.guard_dest",return_value=dst):
                core.promote({},src)
                core.promote({},src)
                (src/"content.json").write_text("changed")
                with self.assertRaises(core.Blocked): core.promote({},src)
    def test_artifact_escape(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d);(p/"unexpected").touch()
            with self.assertRaises(core.Blocked): core.inventory(p)
            (p/"unexpected").unlink();(p/"content.json").symlink_to("/etc/passwd")
            with self.assertRaises(core.Blocked): core.inventory(p)

if __name__=="__main__": unittest.main()
