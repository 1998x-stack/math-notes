"""Serialized, crash-recoverable LOCAL Git commits; never push or publish."""
from __future__ import annotations
import hashlib, json, os, re, subprocess, threading, time
from pathlib import Path
from .core import ROOT, STATE, UnsafeRuntime, atomic_json, read, sha, edition_packets, guard_dest

def _lock_error(stderr):
    text=stderr.decode(errors="replace") if isinstance(stderr,bytes) else str(stderr or "")
    return "index.lock" in text and ("File exists" in text or "Unable to create" in text)

class Journal:
    def __init__(self, root=ROOT, state=STATE):
        self.root=Path(root).resolve(); self.state=Path(state)
        self.lock=threading.RLock()
        self.pending=self.state/"git-pending.json"
        self.poisoned=False
        self.lock_retries=5
        self.lock_delay=.2
        self.branch=self.git("symbolic-ref","--quiet","HEAD").decode().strip()
        if not self.branch.startswith("refs/heads/"): raise UnsafeRuntime("Git requires a named local branch")

    def git(self,*args,check=True):
        delay=self.lock_delay
        for attempt in range(self.lock_retries+1):
            try:
                p=subprocess.run(["git","-c","core.hooksPath=/dev/null","-C",str(self.root),*args],
                                 stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=120)
            except (OSError,subprocess.TimeoutExpired) as e: raise UnsafeRuntime("Git unavailable or timed out") from e
            if p.returncode and _lock_error(p.stderr) and attempt<self.lock_retries:
                # External Git may briefly hold index.lock. Wait and retry; never remove it.
                time.sleep(delay); delay=min(delay*2,2); continue
            if check and p.returncode:
                raise UnsafeRuntime("Git "+args[0]+" failed: "+p.stderr.decode(errors="replace")[-1200:])
            return p.stdout if check else p

    def _rel(self,p):
        """Canonical POSIX path under the checkout, preserving scope/symlink checks."""
        raw=Path(p)
        try:
            rel=raw.relative_to(self.root)
            base=self.root
        except ValueError:
            resolved=raw.resolve(strict=False)
            if not resolved.is_relative_to(self.root):
                raise UnsafeRuntime("Git path outside checkout")
            rel=resolved.relative_to(self.root); base=self.root
        q=base
        for part in rel.parts:
            q=q/part
            if q.is_symlink(): raise UnsafeRuntime("symlink in Git path")
        return rel.as_posix()

    def check_branch(self):
        if self.git("symbolic-ref","--quiet","HEAD").decode().strip()!=self.branch:
            raise UnsafeRuntime("Git branch changed during run")

    def staged(self):
        return set(self.git("diff","--cached","--name-only","-z").decode().rstrip("\0").split("\0"))-{""}

    def path(self,rel):
        p=self.root/rel
        if not isinstance(rel,str) or Path(rel).is_absolute() or ".." in Path(rel).parts or Path(rel).as_posix()!=rel:
            raise UnsafeRuntime("invalid Git path")
        if not (rel.startswith("scripts/audit/") or rel.startswith("notes/")):
            raise UnsafeRuntime("Git path outside audit/notes")
        for q in (p,*p.parents):
            if q==self.root: break
            if q.is_symlink(): raise UnsafeRuntime("symlink in Git path")
        resolved=p.resolve(strict=False)
        if not resolved.is_relative_to(self.root): raise UnsafeRuntime("Git path outside checkout")
        if not resolved.is_file(): raise UnsafeRuntime("missing Git artifact "+rel)
        return resolved

    def head_matches(self,files):
        for rel,digest in files.items():
            p=self.git("show","HEAD:"+rel,check=False)
            if p.returncode or hashlib.sha256(p.stdout).hexdigest()!=digest: return False
        return True

    def _apply(self,tx):
        self.check_branch()
        if tx["branch"]!=self.branch: raise UnsafeRuntime("pending commit belongs to another branch")
        files=tx["files"]; paths=sorted(files)
        if not paths: raise UnsafeRuntime("empty Git transaction")
        for rel,h in files.items():
            if sha(self.path(rel))!=h: raise UnsafeRuntime("pending Git file changed: "+rel)
        staged=self.staged()
        if staged-set(paths): raise UnsafeRuntime("unrelated staged changes; refusing to commit")
        if self.head_matches(files):
            if staged: raise UnsafeRuntime("unexpected staged state after recovered commit")
        else:
            # The normal index is used so HEAD and index remain consistent. Only these
            # files may be staged; no reset, stash, amend, force or whole-tree add.
            self.git("add","--",*paths)
            staged=self.staged()
            if not staged or staged-set(paths): raise UnsafeRuntime("unexpected Git index contents")
            for rel in paths:
                blob=self.git("show",":"+rel)
                if hashlib.sha256(blob).hexdigest()!=files[rel]:
                    raise UnsafeRuntime("Git filter/index changed artifact: "+rel)
            self.git("commit","--only","-m",tx["message"],"--",*paths)
            if not self.head_matches(files) or self.staged():
                raise UnsafeRuntime("Git commit verification failed")
        self.pending.unlink(missing_ok=True)
        return self.git("rev-parse","HEAD").decode().strip()

    def prepare(self):
        with self.lock:
            self.check_branch()
            self.git("rev-parse","--verify","HEAD")
            self.git("var","GIT_AUTHOR_IDENT"); self.git("var","GIT_COMMITTER_IDENT")
            if self.git("rev-parse","--show-toplevel").decode().strip()!=str(self.root):
                raise UnsafeRuntime("runner root is not Git checkout root")
            if (self.state/"branch-migration-pending.json").exists():
                raise UnsafeRuntime("pending branch migration; replay migration-apply")
            binding=self.state/"git-branch.json"
            if binding.exists() and read(binding)!={"branch":self.branch}:
                raise UnsafeRuntime("local queue is bound to another branch; use the original branch")
            if not binding.exists(): atomic_json(binding,{"branch":self.branch})
            if self.pending.exists(): self._apply(read(self.pending))
            if self.staged(): raise UnsafeRuntime("commit or unstage your existing staged changes before run")
            # Receipt may have been persisted just before the transaction was created.
            for receipt in sorted((self.state/"git-receipts").glob("*.json")):
                event=read(receipt)
                self._event(event)
                receipt.unlink()
            self.poisoned=False

    def before_call(self):
        with self.lock:
            if self.poisoned or self.pending.exists(): raise UnsafeRuntime("Git journal needs recovery; stop run")
            self.check_branch()
            if self.staged(): raise UnsafeRuntime("unexpected staged changes before Pi call")

    def commit(self,files,message):
        with self.lock:
            try:
                if self.poisoned or self.pending.exists(): raise UnsafeRuntime("pending Git transaction; restart to recover")
                self.check_branch()
                if self.staged(): raise UnsafeRuntime("unrelated staged changes")
                tx={"branch":self.branch,"files":files,"message":message}
                atomic_json(self.pending,tx)
                return self._apply(tx)
            except BaseException:
                self.poisoned=True
                raise

    def _event(self,event):
        topic=event["topic_id"]; fingerprint=event["fingerprint"]; call=event["call_id"]
        if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9-]*",topic) or not re.fullmatch(r"[0-9a-f]{64}",fingerprint) or not re.fullmatch(r"[0-9a-f]{32}",call):
            raise UnsafeRuntime("invalid audit event identity")
        rel=f"scripts/audit/{topic}/{fingerprint}/{call}.json"
        p=self.root/rel
        for q in (p,*p.parents):
            if q==self.root: break
            if q.is_symlink(): raise UnsafeRuntime("symlink in audit path")
        if p.exists():
            if read(p)!=event: raise UnsafeRuntime("audit receipt collision")
        else: atomic_json(p,event)
        return self.commit({rel:sha(p)},f"notes({topic}): {event['role']} {event['outcome']} [{call[:8]}]")

    def record(self,event):
        with self.lock:
            # Durable outbox precedes any tracked worktree write. Pending/outbox
            # are local ignored state; on restart exact hashes avoid duplicate commits.
            p=self.state/"git-receipts"/(event["call_id"]+".json")
            atomic_json(p,event)
            try:
                h=self._event(event)
                p.unlink()
                return h
            except BaseException:
                self.poisoned=True
                raise

    def finalize(self,packet,seal):
        with self.lock:
            files={}
            for ep in edition_packets(packet):
                dest=guard_dest(ep)
                for name,h in seal[ep["variant"]].items():
                    rel=self._rel(dest/name)
                    if sha(self.path(rel))!=h: raise UnsafeRuntime("final artifact differs from seal")
                    files[rel]=h
            return self.commit(files,f"notes({packet['topic_id']}): commit six reviewed editions")
