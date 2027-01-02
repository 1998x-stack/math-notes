"""Restartable file publication. Only known preimages or exact verified outputs are resumable."""

from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

from .journal import atomic, digest, encode, require


def git(root, *args, raw=False):
    p = subprocess.run(["git", *args], cwd=root, capture_output=True, timeout=300)
    if p.returncode:
        raise RuntimeError(
            p.stderr.decode(errors="replace")[-1200:] or f"git {args[0]} failed"
        )
    return p.stdout if raw else p.stdout.decode().strip()


def safe(root, name):
    p = root / name
    require(
        not Path(name).is_absolute()
        and ".." not in Path(name).parts
        and not p.is_symlink()
        and p.resolve() == p,
        f"unsafe path {name}",
    )
    return p


def hashes(base):
    require(base.is_dir() and base.resolve() == base, "unsafe topic root")
    files = {}
    for p in sorted(base.rglob("*")):
        require(
            not p.is_symlink() and (p.is_dir() or p.is_file()), "linked or special file"
        )
        if p.is_file() and p.name != ".DS_Store":
            files[p.relative_to(base).as_posix()] = digest(p.read_bytes())
    return files


def editable(name):
    parts = Path(name).parts
    return (
        len(parts) in (3, 4)
        and parts[0] in ("en", "zh-CN")
        and parts[1] in ("xiaohongshu", "douyin", "wechat")
        and (
            parts[2:] in (("content.json",), ("note.html",), ("review.md",))
            or (
                parts[2] == "png"
                and len(parts) == 4
                and (parts[3] == "manifest.json" or parts[3].endswith(".png"))
            )
        )
    )


class Operation:
    def __init__(self, db, root, rel, context, evaluate, hook=lambda point: None):
        self.j, self.root, self.rel = db, root.resolve(), rel
        self.context, self.evaluate, self.hook = context, evaluate, hook

    def git(self, *args, **kw):
        return git(self.root, *args, **kw)

    def prepare(self, topic):
        base = safe(self.root, self.rel)
        head = self.git("rev-parse", "HEAD")
        require(
            not self.git("status", "--porcelain", "-uall", "--", self.rel),
            "uncommitted topic",
        )
        before = hashes(base)
        allowed = sorted(p for p in before if editable(p))
        report = f"docs/repair/gotchas/{topic}.md"
        p = safe(self.root, report)
        require(
            not self.git("status", "--porcelain", "-uall", "--", report),
            "uncommitted report",
        )
        prior = digest(p.read_bytes()) if p.exists() else None
        return self.j.start(
            topic,
            base=head,
            rel=self.rel,
            before=before,
            allowed=allowed,
            report=report,
            prior=prior,
            context=self.context(),
            intent="audit all editions, repair verified defects and append evidence",
        )

    def check(self, d, head):
        self.j.fence()
        require(
            self.git("branch", "--show-current") == self.j.inventory["branch"],
            "wrong branch",
        )
        require(self.git("rev-parse", "HEAD") == head, "unexpected HEAD")
        require(
            d["rel"] == self.rel and self.context() == d["context"], "stale context"
        )

    def verify_commit(self, d, sha):
        self.check(d, sha)
        require(
            self.git("show", "-s", "--format=%P", sha) == d["base"], "unexpected parent"
        )
        require(
            f"Snowball-Operation: {d['op']}"
            in self.git("show", "-s", "--format=%B", sha).splitlines(),
            "missing operation trailer",
        )
        names = self.git(
            "diff", "--no-renames", "--name-only", "-z", d["base"], sha, raw=True
        )
        require(
            set(names.decode().split("\0")[:-1]) == set(d["paths"]),
            "unexpected commit paths",
        )
        require(hashes(safe(self.root, self.rel)) == d["output"], "output changed")
        require(
            digest(safe(self.root, d["report"]).read_bytes()) == d["report_hash"],
            "evidence changed",
        )
        require(
            not self.git("status", "--porcelain", "-uall", "--", self.rel, d["report"]),
            "dirty output",
        )
        for name, value in d["paths"].items():
            require(
                digest(self.git("show", sha + ":" + name, raw=True)) == value,
                "Git blob mismatch",
            )

    def run(self, topic):
        d = self.j.active() or self.prepare(topic)
        require(d["topic"] == topic, "different operation active")
        area = safe(self.j.out, "work/" + d["op"])
        stage = area / "candidate"
        source = safe(self.root, self.rel)
        report = safe(self.root, d["report"])
        while True:
            phase = d["phase"]
            self.hook(phase)
            if phase in ("PREPARE", "STAGE", "VERIFY"):
                self.check(d, d["base"])
                require(hashes(source) == d["before"], "source drift")
            if phase == "PREPARE":
                d = self.j.advance(d, "STAGE")
            elif phase == "STAGE":
                # Interrupted exports are disposable. Copy from the exact original on every retry.
                if stage.exists():
                    shutil.rmtree(stage)
                shutil.copytree(source, stage, symlinks=True)
                require(hashes(stage) == d["before"], "copy drift")
                evidence = self.evaluate(stage, d)
                output = hashes(stage)
                require(
                    output.keys() == d["before"].keys(),
                    "unexpected addition or removal",
                )
                changed = [p for p in output if output[p] != d["before"][p]]
                require(set(changed) <= set(d["allowed"]), "out of scope")
                require(
                    evidence["audit"]["outcome"] == ("repair" if changed else "clean")
                    and evidence["review"]["verdict"] == "pass"
                    and evidence["gates"]["ok"],
                    "unsupported outcome",
                )
                prior = report.read_bytes() if report.exists() else b""
                require(
                    (digest(prior) if report.exists() else None) == d["prior"],
                    "report drift",
                )
                record = dict(
                    topic=topic,
                    operation=d["op"],
                    base=d["base"],
                    source=digest(d["before"]),
                    output=digest(output),
                    context=d["context"],
                    changed=changed,
                    evidence=evidence,
                )
                body = prior + audit_text(record).encode()
                atomic(area / "report.md", body)
                paths = {self.rel + "/" + p: output[p] for p in changed}
                paths[d["report"]] = digest(body)
                d = self.j.advance(
                    d,
                    "VERIFY",
                    evidence=evidence,
                    output=output,
                    changed=changed,
                    paths=paths,
                    report_hash=digest(body),
                )
            elif phase == "VERIFY":
                require(hashes(stage) == d["output"], "candidate changed")
                require(
                    digest((area / "report.md").read_bytes()) == d["report_hash"],
                    "report changed",
                )
                require(
                    not self.git(
                        "status", "--porcelain", "-uall", "--", self.rel, d["report"]
                    ),
                    "dirty source",
                )
                d = self.j.advance(d, "APPLY")
            elif phase == "APPLY":
                self.check(d, d["base"])
                actual = hashes(source)
                require(
                    actual.keys() == d["before"].keys()
                    and all(
                        v in (d["before"][p], d["output"][p]) for p, v in actual.items()
                    ),
                    "conflicting source",
                )
                for path, value in d["paths"].items():
                    self.j.fence()
                    dest = safe(self.root, path)
                    now = digest(dest.read_bytes()) if dest.exists() else None
                    if now == value:
                        continue
                    is_report = path == d["report"]
                    name = path.removeprefix(self.rel + "/")
                    require(
                        now == (d["prior"] if is_report else d["before"][name]),
                        "concurrent edit",
                    )
                    data = (
                        safe(area, "report.md") if is_report else safe(stage, name)
                    ).read_bytes()
                    require(digest(data) == value, "candidate hash mismatch")
                    atomic(dest, data)
                    self.hook("COPY")
                d = self.j.advance(d, "COMMIT")
            elif phase == "COMMIT":
                head = self.git("rev-parse", "HEAD")
                if head == d["base"]:
                    self.check(d, head)
                    require(
                        hashes(source) == d["output"]
                        and digest(report.read_bytes()) == d["report_hash"],
                        "precommit drift",
                    )
                    if d["prior"] is None:
                        self.git("add", "-N", "--", d["report"])
                    self.hook("INDEX")
                    self.check(d, head)
                    title = "repair" if d["changed"] else "verify unchanged"
                    self.git(
                        "commit",
                        "--only",
                        "-m",
                        f"audit({topic}): {title} editions",
                        "-m",
                        f"Snowball-Operation: {d['op']}",
                        "--",
                        *d["paths"],
                    )
                    self.hook("GIT")
                    head = self.git("rev-parse", "HEAD")
                self.verify_commit(d, head)
                objects = {
                    p: self.git("rev-parse", head + ":" + p)
                    for p in (self.rel, d["report"])
                }
                d = self.j.advance(
                    d,
                    "RECEIPT",
                    sha=head,
                    objects=objects,
                    evidence_hash=digest(d["evidence"]),
                )
            elif phase == "RECEIPT":
                self.verify_commit(d, d["sha"])
                require(
                    digest(d["evidence"]) == d["evidence_hash"], "evidence mismatch"
                )
                d = self.j.advance(d, "FINALIZE")
                shutil.rmtree(area, ignore_errors=True)
                self.hook("FINALIZE")
                return d
            else:
                raise ValueError("invalid phase")
            self.j.snapshot()


def audit_text(record):
    a = record["evidence"]["audit"]
    v = record["evidence"]["review"]
    return (
        f"\n## {record['topic']} · {a['outcome']}\n\n"
        f"{a['math']}\n\n{v['independent']}\n\n{v['visual']}\n\n"
        f"Operation `{record['operation']}` · {v['strength']}\n\n"
        "Human approval and publication remain separate.\n\n"
        "<details><summary>Reproduction and evidence</summary>\n\n"
        f"```json\n{encode(record)}\n```\n\n</details>\n"
    )
