"""Run from the project root with python -m tools.repair.snowball [status|once|run]."""

from __future__ import annotations

import argparse
import fcntl
import importlib.metadata
import json
import re
import shutil
import subprocess
import sys
import time

from .journal import Journal, digest, encode, project, require
from .transaction import Operation, git
from .evaluate import Evaluator, MODEL, PROVIDER, ROOT, catalog, pi_repair

OUT = ROOT / ".state/snowball"
QUEUE = pi_repair.STATE
BRANCH = "audit/snowball-v2"
WATCH = (
    "tools",
    "tests",
    ".pi/skills/math-note-design",
    ".pi/skills/math-note-repair",
    "schemas",
    "scripts/*.py",
    "data/taxonomy.json",
    "data/research/p0-2026-12-03",
)


def versions():
    names = (
        git(ROOT, "ls-files", "-z", "--", *WATCH, raw=True).decode().split("\0")[:-1]
    )
    return dict(
        rules=digest({name: digest((ROOT / name).read_bytes()) for name in names}),
        python=sys.version.split()[0],
        pi=subprocess.check_output(["pi", "--version"], text=True).strip(),
        evaluator=f"{PROVIDER}/{MODEL}",
        **{
            n: importlib.metadata.version(n)
            for n in ("playwright", "jsonschema", "pillow", "sympy")
        },
    )


def dependencies(rows, topic):
    result = {}
    todo = [topic]
    while todo:
        t = todo.pop()
        if t not in result:
            result[t] = digest(rows[t])
            todo += rows[t]["prerequisite_ids"]
    return result


def reconcile(j, rows, current):
    # Git status covers uncommitted files. Compare committed directory IDs in one traversal.
    git(ROOT, "merge-base", "--is-ancestor", j.inventory["base"], "HEAD")
    dirty = git(
        ROOT,
        "status",
        "--porcelain",
        "-uall",
        "-z",
        "--",
        "notes",
        "docs/repair/gotchas",
        raw=True,
    ).decode()
    tree = git(
        ROOT,
        "ls-tree",
        "-r",
        "-t",
        "-z",
        "HEAD",
        "--",
        "notes",
        "docs/repair/gotchas",
        raw=True,
    )
    objects = {}
    for entry in tree.decode().split("\0")[:-1]:
        head, path = entry.split("\t", 1)
        if head.startswith("040000") or path.startswith("docs/"):
            objects[path] = head.split()[-1]
    commits = set(git(ROOT, "rev-list", j.inventory["base"] + "..HEAD").splitlines())
    for d in list(j.receipts()):
        t = d["topic"]
        reason = None
        if d["sha"] not in commits or digest(d["evidence"]) != d["evidence_hash"]:
            reason = "unreachable receipt or evidence drift"
        elif d["context"] != dict(versions=current, depends=dependencies(rows, t)):
            reason = "validator or catalog dependency changed"
        elif any(
            path in dirty or objects.get(path) != oid
            for path, oid in d["objects"].items()
        ):
            reason = "working or committed topic/evidence drift"
        if reason:
            j.invalidate(t, reason)


def failure(exc):
    message = " ".join(str(exc).split())[:1300]
    kind = (
        "git-lock"
        if "index.lock" in message or "cannot lock ref" in message
        else "provider"
        if isinstance(exc, (TimeoutError, ConnectionError))
        else type(exc).__name__
    )
    normalized = re.sub(r"[0-9a-f]{24,}|\b\d+\b", "?", message.casefold())
    return kind, digest([kind, normalized]), message


def history_attempts(j, topic):
    return j.db.execute(
        "SELECT attempts FROM sb_tasks WHERE topic=?", (topic,)
    ).fetchone()[0]


def step(j, action, topic=None):
    rows = {r["id"]: r for r in catalog.load()}
    branch = git(ROOT, "branch", "--show-current")
    require(branch == BRANCH, "requires " + BRANCH)
    require(
        not git(ROOT, "status", "--porcelain", "-uall", "--", *WATCH, "data/topics"),
        "uncommitted validator or catalog",
    )
    j.seed(rows, branch, git(ROOT, "rev-parse", "HEAD"))
    current = versions()
    reconcile(j, rows, current)
    if action == "retry":
        require(topic in rows, "unknown topic")
        j.invalidate(topic, "explicit re-evaluation")
    report = j.snapshot()
    project(j.out / "versions.json", current)
    if action != "once" or not report["next"]:
        print(encode(report), flush=True)
        return 0 if not report["next"] else 1
    t = report["next"]
    evaluator = Evaluator(j, rows)

    def context():
        live = {r["id"]: r for r in catalog.load()}
        return dict(versions=versions(), depends=dependencies(live, t))

    rel = catalog.note_dir(rows[t]).relative_to(ROOT).as_posix()
    try:
        receipt = Operation(j, ROOT, rel, context, evaluator).run(t)
        print(t, receipt["sha"], flush=True)
    except Exception as exc:
        kind, fp, message = failure(exc)
        d = j.active()
        op = d["op"] if d else None
        with j.tx():
            j.event(
                "failure", op, topic=t, kind_name=kind, fingerprint=fp, reason=message
            )
        count = j.db.execute(
            """SELECT count(*) FROM sb_events WHERE kind='failure'
                    AND json_extract(detail,'$.topic')=? AND json_extract(detail,'$.fingerprint')=?""",
            (t, fp),
        ).fetchone()[0]
        print(t, kind, message, flush=True)
        if (
            not d
            and kind == "ValueError"
            and message in ("uncommitted topic", "uncommitted report")
        ):
            j.defer_preflight(t, message, int(time.time()) + 3600 if count == 1 else 0)
        elif (
            d
            and d["phase"] in ("PREPARE", "STAGE", "VERIFY")
            and kind not in ("git-lock", "provider")
        ):
            retry = (
                int(time.time()) + 3600
                if count == 1 and history_attempts(j, t) < 3
                else 0
            )
            j.block(d, message, retry, evaluator.diagnostics)
            shutil.rmtree(j.out / "work" / d["op"], ignore_errors=True)
        else:
            j.snapshot()
            return 75 if count < 4 else 76
    j.snapshot()
    return 1


def supervise(command, out, sleep=time.sleep):
    """A fresh controller after each operation also loads new evaluator code."""
    with (out / "supervisor.lock").open("a") as handle:
        fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
        attempts = 0
        while not (out / "STOP").exists():
            p = subprocess.Popen(command, cwd=ROOT)
            try:
                code = p.wait(timeout=3900)
            except subprocess.TimeoutExpired:
                p.terminate()
                try:
                    p.wait(30)
                except subprocess.TimeoutExpired:
                    p.kill()
                    p.wait()
                code = 75
            if (out / "STOP").exists():
                break
            if code == 0:
                report = json.loads((out / "checkpoint.json").read_text())
                future = [
                    r["retry"]
                    for r in json.loads((out / "blocked.json").read_text())
                    if r["retry"]
                ]
                if not future:
                    return 0 if not report["unresolved"] else 2
                sleep(max(1, min(300, min(future) - time.time())))
            elif code == 10:
                attempts = 0
            else:
                attempts += 1
                wait = min(30 * 2 ** min(attempts - 1, 6), 1800)
                if code == 76 or attempts > 4:
                    wait = 3600
                project(
                    out / "backoff.json",
                    dict(exit=code, attempts=attempts, wake=int(time.time() + wait)),
                )
                sleep(wait)
    return 2


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["status", "once", "run", "retry"])
    parser.add_argument("topic", nargs="?")
    args = parser.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    if args.action == "run":
        return supervise([sys.executable, "-m", "tools.repair.snowball", "once"], OUT)
    if args.action == "once" and (OUT / "STOP").exists():
        return 2
    try:
        with Journal(QUEUE, OUT) as j:
            result = step(j, args.action, args.topic)
    except BlockingIOError:
        if args.action == "once":
            print(
                "Controller lock held. Deferring without a second writer.", flush=True
            )
            return 75
        if args.action == "status" and (OUT / "checkpoint.json").exists():
            print((OUT / "checkpoint.json").read_text())
            return 0
        raise
    return (10 if result == 1 else result) if args.action == "once" else 0


if __name__ == "__main__":
    sys.exit(main())
