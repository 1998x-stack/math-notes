"""Recovery integration tests; tiny synthetic fixtures test transitions, not teaching quality."""
import contextlib, json, subprocess, tempfile, unittest
from pathlib import Path
from unittest.mock import patch
from scripts import core, queue_db, sync, asset_lifecycle as life, recovery_journal as journal
from scripts.git_journal import Journal
from scripts.review_coverage import report as coverage


class LifecycleIntegrationTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name)
        self.state=self.root/"state"
        self.db=queue_db.connect(self.state/"queue.sqlite")
        self.addCleanup(self.db.close)
        self.stack=contextlib.ExitStack()
        self.addCleanup(self.stack.close)
        self.key="PRI-TEST-001"
        self.packet=core.plan(core.config(),topic="PRI-G01-S1-C01-001")[0]
        # Test isolated canonical paths without touching repository fixtures.
        self.packet["key"]=self.key
        self.packet["topic_id"]=self.key
        self.packet["topic"]["id"]=self.key
        for e in self.packet["editions"]:
            e["dest"]="notes/"+self.key+"/"+e["variant"]
        self.packet.pop("fingerprint")
        self.packet["fingerprint"]=core.digest(self.packet)
        self.stack.enter_context(patch.object(life,"ROOT",self.root))
        self.stack.enter_context(patch.object(life,"STATE",self.state))
        self.stack.enter_context(patch.object(life,"assert_current"))
        self.stack.enter_context(patch.object(life,"guard_dest",side_effect=lambda ep:self.root/ep["dest"]))
        self.stack.enter_context(patch.object(life,"_dest",side_effect=lambda ep:self.root/ep["dest"]))
        for ep in core.edition_packets(self.packet):
            p=self.root/ep["dest"]; p.mkdir(parents=True)
            (p/"content.json").write_text("old synthetic fixture")
            (p/".gitkeep").touch()
        self.git("init","-b","main")
        self.git("config","user.name","Recovery fixture")
        self.git("config","user.email","fixture@example.invalid")
        self.git("add","--","notes")
        self.git("commit","-m","fixture baseline")
        self.journal=Journal(self.root,self.state)
        self.journal.prepare()
        queue_db.enqueue(self.db,[self.packet])
        queue_db.update(self.db,self.key,"MANUAL_REVIEW")
        self.row=dict(self.db.execute("SELECT * FROM jobs").fetchone())
        self.rev="a"*32
        self.folder=life._folder(self.key,self.rev)
        self.base=life._inventory(self.packet,life._paths(self.packet))
        for ep in core.edition_packets(self.packet):
            v=ep["variant"]
            life._copy(self.root/ep["dest"],self.folder/"previous"/v,self.base[v])
            p=self.folder/"ready"/v;p.mkdir(parents=True)
            (p/"content.json").write_text("new synthetic fixture")
        self.new=life._inventory(self.packet,{v:self.folder/"ready"/v for v in self.base})
        # Stubbed evidence for state-machine tests only.
        math={"verdict":"pass","evidence":["synthetic fixture, not real review"]}
        visual={"verdict":"pending"}
        core.atomic_json(self.folder/"math-review.json",math)
        core.atomic_json(self.folder/"visual-reviews.json",visual)
        life._receipt(self.folder,self.packet,self.row,"revision",self.base,self.new,
                      self.git("rev-parse","HEAD").strip(),math,visual)
        self.old_seal=self.state/"work"/self.key/self.packet["fingerprint"]/"seal.json"
        core.atomic_json(self.old_seal,self.base)

    def git(self,*args):
        return subprocess.check_output(["git","-C",str(self.root),*args],stderr=subprocess.STDOUT).decode()

    def test_revision_replays_interrupted_rename_then_requires_git_commit(self):
        import os
        original=os.rename
        def interrupted(src,dst):
            original(src,dst)
            if Path(dst).parent.name=="displaced": raise RuntimeError("injected after old dir move")
        with patch("scripts.asset_lifecycle.os.rename",side_effect=interrupted):
            with self.assertRaises(RuntimeError):
                life.apply_revision(self.db,self.packet,self.rev,self.journal)
        with self.assertRaises(core.Blocked): life.assert_idle()
        result=life.apply_revision(self.db,self.packet,self.rev,self.journal)
        self.assertEqual(result["status"],"INSTALLED_NOT_SEALED")
        self.assertEqual(core.read(self.old_seal),self.base)
        with self.assertRaisesRegex(core.Blocked,"Git HEAD"):
            life.reseal(self.db,self.packet,self.rev,self.journal)
        self.git("add","-A","--","notes/"+self.key)
        self.git("commit","-m","fixture revision")
        sealed=life.reseal(self.db,self.packet,self.rev,self.journal)
        self.assertEqual(sealed["status"],"MANUAL_REVIEW")
        self.assertEqual(core.read(self.old_seal),self.base)
        self.assertEqual(core.read(self.state/"work"/self.key/sealed["fingerprint"]/"seal.json"),self.new)
        self.assertEqual(life.reseal(self.db,self.packet,self.rev,self.journal)["fingerprint"],sealed["fingerprint"])
        # A successful receipt remains idempotent after unrelated Git commits.
        pinned=sealed["git_commit"]
        (self.root/"unrelated.txt").write_text("unrelated change")
        self.git("add","--","unrelated.txt")
        self.git("commit","-m","unrelated change")
        self.assertEqual(life.reseal(self.db,self.packet,self.rev,self.journal)["git_commit"],pinned)
        life.assert_idle()
        self.assertEqual(life._inventory(self.packet,life._paths(self.packet)),self.new)
        with patch("scripts.sync.STATE",self.state),patch("scripts.sync.guard_dest",side_effect=lambda ep:self.root/ep["dest"]):
            self.assertEqual(sync.reconcile(self.db,[self.packet],refresh=True)["reused"],[self.key])

    def test_uncommitted_base_refused(self):
        p=next(iter(life._paths(self.packet).values()))
        (p/"content.json").write_text("external edit")
        with self.assertRaises(core.Blocked):
            life.apply_revision(self.db,self.packet,self.rev,self.journal)
        self.assertEqual((p/"content.json").read_text(),"external edit")

    def test_coverage_is_advisory(self):
        result=coverage({"id":"fixture","description":"Counting and sorting","related_terms":["计数","分类"]},
                        {"zh-CN":{"cards":[{"title":"计数"}]}})
        self.assertEqual(result["unmatched_terms"],["分类"])
        self.assertEqual(result["status"],"EDITORIAL_REVIEW_REQUIRED")

    def test_compatible_checkpoint_preserves_attempts(self):
        queue_db.update(self.db,self.key,"FAILED","fixture failure")
        self.db.execute("UPDATE jobs SET attempts=3 WHERE key=?",(self.key,))
        self.db.commit()
        # Empty slots: exercise migration, not note modification in production.
        for path in life._paths(self.packet).values():
            (path/"content.json").unlink()
        self.old_seal.unlink()
        cp={"round":2,"candidate":{"zh-CN":{},"en":{}},"previous":None,"feedback":None}
        core.atomic_json(self.old_seal.parent/"checkpoint.json",cp)
        new=dict(self.packet,skill_hash="new-skill")
        new.pop("fingerprint");new["fingerprint"]=core.digest(new)
        with patch("scripts.sync.STATE",self.state),patch("scripts.sync.guard_dest",side_effect=lambda ep:self.root/ep["dest"]):
            result=sync.reconcile(self.db,[new],refresh=True)
        row=dict(self.db.execute("SELECT * FROM jobs").fetchone())
        self.assertEqual(result["refreshed"],[self.key])
        self.assertEqual((row["status"],row["attempts"],row["error"]),("FAILED",3,"fixture failure"))
        self.assertEqual(core.read(self.state/"work"/self.key/new["fingerprint"]/"checkpoint.json"),cp)
        self.assertEqual(core.read(self.old_seal.parent/"checkpoint.json"),cp)
