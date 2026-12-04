"""Regression checks for explicit, non-destructive queue recovery."""
import contextlib
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from scripts import core, queue_db, recovery_ops as ops


class RecoveryTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name)
        self.db=queue_db.connect(self.root/"q.sqlite")
        self.addCleanup(self.db.close)
        self.addCleanup(patch.stopall)
        patch("scripts.recovery_ops.STATE",self.root/"state").start()
        patch("scripts.recovery_ops.guard_dest",side_effect=lambda ep:Path(ep["dest"])).start()
        self.key="PRI-TEST-001"
        self.old=self.packet("a")
        self.current=self.packet("b")
        for ep in core.edition_packets(self.old):
            Path(ep["dest"]).mkdir(parents=True)
        queue_db.enqueue(self.db,[self.old])
        queue_db.update(self.db,self.key,"BLOCKED","repair budget exhausted; see checkpoint and logs")
        self.before={"round":9,"candidate":None,"previous":{"zh-CN":{},"en":{}},
                     "feedback":{"gate":"math","review":{"verdict":"needs_fix"}}}
        self.work=ops._work(self.old)
        core.atomic_json(self.work/"checkpoint.json",self.before)
        core.atomic_json(self.work/"runtime.json",{"old":True})
        core.atomic_json(self.work/"reviews"/"old.json",{"verdict":"pass"})
        self.cfg={"repair_rounds":8}

    def packet(self,skill):
        ed=[]
        for l in ("zh-CN","en"):
            for p in ("xiaohongshu","douyin","wechat"):
                v=("xhs" if p=="xiaohongshu" else p)+("-zh-cn" if l=="zh-CN" else "-en")
                ed.append({"variant":v,"language":l,"platform":p,"dest":str(self.root/"slots"/v)})
        packet={"key":self.key,"topic_id":self.key,"topic":{"id":self.key},
                "source_hash":"source","skill_hash":skill,"routing":{},"editions":ed}
        packet["fingerprint"]=core.digest(packet)
        return packet

    def row(self):
        return dict(self.db.execute("SELECT * FROM jobs WHERE key=?",(self.key,)).fetchone())

    def test_migration_preserves_draft_and_does_not_copy_caches(self):
        result=ops.resume_exhausted(self.db,self.row(),self.current,self.cfg)
        self.assertEqual(result["status"],"PENDING")
        self.assertEqual(self.row()["fingerprint"],self.current["fingerprint"])
        self.assertEqual(core.read(self.work/"checkpoint.json"),self.before)
        dest=ops._work(self.current)
        after=core.read(dest/"checkpoint.json")
        self.assertEqual(after["round"],0)
        self.assertEqual(after["previous"],self.before["previous"])
        self.assertEqual(after["feedback"],self.before["feedback"])
        self.assertEqual({p.name for p in dest.iterdir()},{"checkpoint.json"})
        self.assertEqual(core.read(Path(result["archive"])/"checkpoint.json"),self.before)

    def test_same_fingerprint_archives_before_reset(self):
        result=ops.resume_exhausted(self.db,self.row(),self.old,self.cfg)
        self.assertEqual(core.read(self.work/"checkpoint.json")["round"],0)
        self.assertEqual(core.read(Path(result["archive"])/"checkpoint.json"),self.before)
        self.assertTrue((self.work/"runtime.json").is_file())

    def test_nonempty_slot_refused(self):
        ep=core.edition_packets(self.old)[0]
        Path(ep["dest"],"note.html").write_text("protected")
        with self.assertRaises(core.Blocked):
            ops.resume_exhausted(self.db,self.row(),self.current,self.cfg)
        self.assertEqual(self.row()["status"],"BLOCKED")
        self.assertEqual(Path(ep["dest"],"note.html").read_text(),"protected")

    def test_changed_source_refused(self):
        current=dict(self.current,source_hash="changed")
        current.pop("fingerprint")
        current["fingerprint"]=core.digest(current)
        with self.assertRaises(core.Blocked):
            ops.resume_exhausted(self.db,self.row(),current,self.cfg)
        self.assertEqual(core.read(self.work/"checkpoint.json"),self.before)

    def test_missing_seal_not_adopted(self):
        with self.assertRaisesRegex(core.Blocked,"original seal absent"):
            ops.recover_known_seal(self.db,self.current,self.cfg)
        self.assertEqual(self.row()["status"],"BLOCKED")
        self.assertFalse((self.work/"seal.json").exists())

    def test_existing_new_work_not_overwritten(self):
        dest=ops._work(self.current)
        core.atomic_json(dest/"checkpoint.json",{"round":3})
        with self.assertRaises(core.Blocked):
            ops.resume_exhausted(self.db,self.row(),self.current,self.cfg)
        self.assertEqual(core.read(dest/"checkpoint.json"),{"round":3})

    def test_corrected_candidate_requires_validation(self):
        path=self.root/"candidate.json"
        core.atomic_json(path,{"zh-CN":{},"en":{}})
        with patch("scripts.recovery_ops.validate_bundle",side_effect=ValueError("invalid")):
            with self.assertRaises(ValueError):
                ops.resume_exhausted(self.db,self.row(),self.current,self.cfg,path)
        self.assertEqual(self.row()["status"],"BLOCKED")
        self.assertEqual(core.read(self.work/"checkpoint.json"),self.before)

    def test_crash_after_checkpoint_before_queue_update_replays(self):
        from scripts import recovery_journal as journal
        original=journal.atomic_json
        def interrupt(path,value):
            original(path,value)
            if Path(path)==self.work/"checkpoint.json":
                raise RuntimeError("injected interruption after checkpoint write")
        with patch("scripts.recovery_journal.atomic_json",side_effect=interrupt):
            with self.assertRaises(RuntimeError):
                ops.resume_exhausted(self.db,self.row(),self.old,self.cfg)
        self.assertEqual(self.row()["status"],"BLOCKED")
        self.assertEqual(core.read(self.work/"checkpoint.json")["round"],0)
        got=ops.resume_exhausted(self.db,self.row(),self.old,self.cfg)
        self.assertEqual(got["status"],"PENDING")
        self.assertEqual(self.row()["status"],"PENDING")
        self.assertIsNone(journal.pending(self.root/"state",self.key))

    def test_exhausted_sync_preserves_checkpoint(self):
        from scripts import sync
        with patch("scripts.sync.STATE",self.root/"state"), patch("scripts.sync.guard_dest",side_effect=lambda ep:Path(ep["dest"])):
            report=sync.reconcile(self.db,[self.current],refresh=True)
        self.assertEqual(self.row()["status"],"BLOCKED")
        self.assertEqual(self.row()["fingerprint"],self.old["fingerprint"])
        self.assertEqual(core.read(self.work/"checkpoint.json"),self.before)
        self.assertEqual(len(report["blocked"]),1)
