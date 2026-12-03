"""Real local Git repository fixtures, without Docker or a model."""
import concurrent.futures, hashlib, subprocess, tempfile, threading, time, unittest
from pathlib import Path
from unittest.mock import patch
from scripts.core import UnsafeRuntime, read, sha
from scripts.git_journal import Journal

class GitJournalTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.root=Path(self.tmp.name)
        self.state=self.root/"scripts/state"
        self.git("init","-q","-b","production")
        self.git("config","user.name","Fixture")
        self.git("config","user.email","fixture@example.invalid")
        self.git("config","commit.gpgsign","false")
        (self.root/".gitignore").write_text("scripts/state/\n")
        (self.root/"other.txt").write_text("original")
        self.git("add",".gitignore","other.txt")
        self.git("commit","-qm","base")
        self.j=Journal(self.root,self.state); self.j.prepare()
    def tearDown(self): self.tmp.cleanup()
    def git(self,*args):
        return subprocess.check_output(["git","-C",str(self.root),*args],stderr=subprocess.STDOUT).decode().strip()
    def event(self,n,role="generate"):
        return {"topic_id":"PRI-G01-S1-C01-001","fingerprint":"a"*64,"call_id":f"{n:032x}",
                "role":role,"outcome":"completed","output_sha256":"b"*64}
    def test_serial_commits_and_no_other_files(self):
        (self.root/"other.txt").write_text("uncommitted user edit")
        events=[self.event(1),self.event(2,"review_math")]
        with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
            commits=list(pool.map(self.j.record,events))
        self.assertEqual(len(set(commits)),2)
        self.assertEqual(self.git("rev-list","--count","HEAD"),"3")
        self.assertEqual(self.git("show","HEAD:other.txt"),"original")
        self.assertEqual(self.git("diff","--cached","--name-only"),"")
        self.assertEqual(self.git("diff","--name-only"),"other.txt")
        self.assertEqual(len(list((self.root/"scripts/audit").rglob("*.json"))),2)
    def test_recovery_from_failed_commit(self):
        original=self.j.git
        def fail(*args,**kwargs):
            if args[0]=="commit": raise UnsafeRuntime("simulated failure")
            return original(*args,**kwargs)
        with patch.object(self.j,"git",side_effect=fail):
            with self.assertRaises(UnsafeRuntime): self.j.record(self.event(3))
        self.assertTrue(self.j.pending.exists())
        recovered=Journal(self.root,self.state); recovered.prepare()
        self.assertEqual(self.git("rev-list","--count","HEAD"),"2")
        self.assertFalse(recovered.pending.exists())
        self.assertEqual(list((self.state/"git-receipts").glob("*.json")),[])
        recovered.prepare()
        self.assertEqual(self.git("rev-list","--count","HEAD"),"2")
    def test_reject_user_staging_and_branch_change(self):
        (self.root/"other.txt").write_text("user staged")
        self.git("add","other.txt")
        with self.assertRaises(UnsafeRuntime): self.j.before_call()
        self.assertEqual(self.git("diff","--cached","--name-only"),"other.txt")
        self.git("restore","--staged","other.txt")
        self.git("switch","-c","other")
        with self.assertRaises(UnsafeRuntime): self.j.before_call()
    def test_external_index_lock_retry_does_not_remove_lock(self):
        lock=self.root/".git/index.lock"; lock.write_text("")
        def release():
            time.sleep(.15); lock.unlink()
        t=threading.Thread(target=release); t.start()
        self.j.lock_retries=5; self.j.lock_delay=.05
        self.j.record(self.event(9))
        t.join()
        self.assertEqual(self.git("rev-list","--count","HEAD"),"2")
        self.assertFalse(lock.exists())
        lock.write_text("")
        self.j.lock_retries=1; self.j.lock_delay=.01
        with self.assertRaises(UnsafeRuntime): self.j.record(self.event(10))
        self.assertTrue(lock.exists())

    def test_final_commit_only_sealed_artifacts(self):
        dest=self.root/"notes/topic/zh-CN/xiaohongshu"; dest.mkdir(parents=True)
        artifact=dest/"content.json"; artifact.write_text("{}")
        packet={"topic_id":"PRI-G01-S1-C01-001"}
        with patch("scripts.git_journal.edition_packets",return_value=[{"variant":"xhs-zh-cn"}]),patch("scripts.git_journal.guard_dest",return_value=dest):
            seal={"xhs-zh-cn":{"content.json":sha(artifact)}}
            self.j.finalize(packet,seal)
            self.j.finalize(packet,seal)
            self.assertEqual(self.git("rev-list","--count","HEAD"),"2")
            artifact.write_text("changed")
            with self.assertRaises(UnsafeRuntime): self.j.finalize(packet,seal)
if __name__=="__main__": unittest.main()
