"""Authoritative bridge between the repair queue and .state/ for the state-persistent extension.

The repair queue (SQLite at ~/.local/share/math-notes-repair/queue.db, owned by
tools/repair_queue.py) stays the single source of truth. This module only

  * materialises a reviewable snapshot into .state/ (manifest.json + task-<ID>.json),
  * validates that snapshot against the live queue so a missing/deleted/corrupt
    record can never look like completion,
  * records verified state transitions back into the queue + snapshot.

Usage
  python tools/persistent_state.py snapshot
  python tools/persistent_state.py status --json
  python tools/persistent_state.py complete  TOPIC --commit SHA --reason TEXT  (SHA must exist in git)
  python tools/persistent_state.py blocker   TOPIC --cause TEXT --action TEXT [--kind external]
  python tools/persistent_state.py reopen    TOPIC --reason TEXT

Canonical task statuses exposed to the extension (queue state in parentheses):
  completed            committed
  verified_no_change   unchanged
  needs-review         partial
  blocked              blocked
  failed               error
  in_progress          claimed / ready / editing / checking / exporting / publishing
  pending              pending / anything unknown

`committed` and `unchanged` are the only terminal statuses. `blocked` stays
outstanding unless a task record carries a blocker with kind "external" and a
concrete required action, in which case it is an explicit, reported external
blocker instead of silently "done".
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STATE_DIR = Path(os.environ.get("MATH_NOTES_PERSISTENT_STATE", ROOT / ".state"))
QUEUE = Path(os.environ.get("MATH_NOTES_REPAIR_STATE", Path.home() / ".local/share/math-notes-repair")) / "queue.db"

TERMINAL = ("committed", "unchanged")
STATUS = {
    "committed": "completed",
    "unchanged": "verified_no_change",
    "partial": "needs-review",
    "blocked": "blocked",
    "error": "failed",
    "pending": "pending",
}
OUTSTANDING = ("blocked", "needs-review", "failed", "in_progress", "pending")
MANIFEST_SCHEMA = 1


def _now() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def _atomic(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=str(path.parent), prefix=path.name + ".", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            fh.write(text)
        os.replace(tmp, path)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)


def _connect(readonly: bool):
    import sqlite3

    if not QUEUE.exists():
        raise FileNotFoundError(f"queue database missing: {QUEUE}")
    if readonly:
        db = sqlite3.connect(f"file:{QUEUE}?mode=ro", uri=True, timeout=10)
    else:
        db = sqlite3.connect(str(QUEUE), timeout=15)
    db.row_factory = sqlite3.Row
    return db


def canonical(queue_state: str) -> str:
    return STATUS.get(queue_state or "", "in_progress" if (queue_state or "") in {
        "claimed", "ready", "editing", "checking", "exporting", "publishing"} else "pending")


def read_live() -> list[dict]:
    db = _connect(readonly=True)
    try:
        rows = db.execute(
            "SELECT topic, tier, state, rounds, attempts, commit_sha, reason, updated "
            "FROM topics ORDER BY tier, topic"
        ).fetchall()
    finally:
        db.close()
    return [dict(r) for r in rows]


def digest_of(tasks: list[tuple[str, str]]) -> str:
    payload = "\n".join(f"{tid}:{status}" for tid, status in sorted(tasks))
    return hashlib.sha256(payload.encode()).hexdigest()


def load_blockers() -> dict[str, dict]:
    """External blocker metadata recorded next to the snapshot (task files)."""
    out: dict[str, dict] = {}
    if not STATE_DIR.exists():
        return out
    for path in STATE_DIR.glob("task-*.json"):
        try:
            rec = json.loads(path.read_text(encoding="utf-8"))
        except Exception:
            continue
        if not isinstance(rec, dict):
            continue
        blocker = rec.get("blocker")
        if isinstance(blocker, dict) and isinstance(rec.get("id"), str) and rec["id"]:
            out[rec["id"]] = blocker
    return out


def snapshot() -> dict:
    live = read_live()
    blockers = load_blockers()
    tasks = []
    for row in live:
        status = canonical(row["state"])
        rec = {
            "id": row["topic"],
            "status": status,
            "queue_state": row["state"],
            "tier": row["tier"],
            "rounds": row["rounds"],
            "attempts": row["attempts"],
            "updated": row["updated"],
        }
        if row.get("commit_sha"):
            rec["commit"] = row["commit_sha"]
        if row.get("reason"):
            rec["reason"] = str(row["reason"])[:400]
        if row["topic"] in blockers and status in ("blocked", "needs-review", "failed"):
            rec["blocker"] = blockers[row["topic"]]
        tasks.append(rec)

    counts: dict[str, int] = {}
    for rec in tasks:
        counts[rec["status"]] = counts.get(rec["status"], 0) + 1
    outstanding = [r for r in tasks if r["status"] in OUTSTANDING]
    actionable = [r for r in outstanding
                  if not (r["status"] == "blocked" and isinstance(r.get("blocker"), dict)
                          and r["blocker"].get("kind") == "external"
                          and r["blocker"].get("required_action"))]
    manifest = {
        "schema": MANIFEST_SCHEMA,
        "generated_at": _now(),
        "source": f"repair queue sqlite ({QUEUE.name})",
        "queue_db": str(QUEUE),
        "expected_topics": len(tasks),
        "counts": counts,
        "digest": digest_of([(t["id"], t["status"]) for t in tasks]),
        "terminal_statuses": list(TERMINAL),
        "outstanding_statuses": list(OUTSTANDING),
        "outstanding": [r["id"] for r in outstanding],
        "actionable": [r["id"] for r in actionable],
        "external_blockers": [r["id"] for r in outstanding if r not in actionable],
    }
    _atomic(STATE_DIR / "manifest.json", json.dumps(manifest, ensure_ascii=False, indent=1) + "\n")

    # One small record per outstanding task; stale records are removed so the
    # directory never advertises resolved work.
    keep = {r["id"] for r in outstanding}
    for path in STATE_DIR.glob("task-*.json"):
        tid = path.stem[len("task-"):]
        if tid not in keep:
            path.unlink()
    for rec in outstanding:
        _atomic(STATE_DIR / f"task-{rec['id']}.json",
                json.dumps(rec, ensure_ascii=False, indent=1) + "\n")
    return manifest


def validate(live: list[dict] | None = None) -> dict:
    problems: list[str] = []
    manifest_path = STATE_DIR / "manifest.json"
    manifest = None
    if not manifest_path.exists():
        problems.append("manifest.json missing")
    else:
        try:
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        except Exception as exc:
            problems.append(f"manifest.json unreadable: {exc}")
    if manifest is not None:
        if not isinstance(manifest, dict) or manifest.get("schema") != MANIFEST_SCHEMA:
            problems.append("manifest.json schema mismatch")
        elif not isinstance(manifest.get("expected_topics"), int) or manifest["expected_topics"] <= 0:
            problems.append("manifest.json expected_topics invalid")
        elif not isinstance(manifest.get("digest"), str) or len(manifest["digest"]) != 64:
            problems.append("manifest.json digest invalid")
    live = read_live() if live is None else live
    if not live:
        problems.append("queue has no task rows")
    statuses = {}
    records_missing = []
    for row in live:
        tid, state = row["topic"], row["state"]
        status = canonical(state)
        statuses[tid] = status
        if status in OUTSTANDING:
            path = STATE_DIR / f"task-{tid}.json"
            if not path.exists():
                records_missing.append(tid)
                continue
            try:
                rec = json.loads(path.read_text(encoding="utf-8"))
            except Exception:
                problems.append(f"task record unreadable: {tid}")
                continue
            if not isinstance(rec, dict) or rec.get("id") != tid or rec.get("status") != status:
                problems.append(f"task record stale: {tid}")
    if records_missing:
        problems.append(f"task records missing: {len(records_missing)} ({records_missing[:3]})")
    if manifest is not None and isinstance(manifest, dict):
        expected = manifest.get("expected_topics")
        if isinstance(expected, int) and expected != len(live):
            problems.append(f"inventory size changed: manifest {expected} vs live {len(live)}")
        manifest_outstanding = set(manifest.get("outstanding") or [])
        live_outstanding = {t for t, s in statuses.items() if s in OUTSTANDING}
        if manifest_outstanding != live_outstanding:
            problems.append("outstanding set differs from manifest (snapshot stale)")
        declared = manifest.get("digest")
        if isinstance(declared, str) and declared != digest_of(list(statuses.items())):
            problems.append("digest mismatch (snapshot stale)")

    live_outstanding = sorted(t for t, s in statuses.items() if s in OUTSTANDING)
    blockers = load_blockers()
    actionable = [t for t in live_outstanding
                  if not (statuses[t] == "blocked" and isinstance(blockers.get(t), dict)
                          and blockers[t].get("kind") == "external"
                          and blockers[t].get("required_action"))]
    counts: dict[str, int] = {}
    for status in statuses.values():
        counts[status] = counts.get(status, 0) + 1
    return {
        "ok": not problems,
        "problems": problems,
        "generated_at": _now(),
        "queue_db": str(QUEUE),
        "expected_topics": len(live),
        "counts": counts,
        "digest": digest_of(list(statuses.items())),
        "outstanding": live_outstanding,
        "actionable": sorted(actionable),
        "external_blockers": sorted(set(live_outstanding) - set(actionable)),
    }


def _record_queue(topic: str, state: str, *, commit: str | None, reason: str | None) -> None:
    sys.path.insert(0, str(ROOT / "tools"))
    import repair_queue as rq

    db = _connect(readonly=False)
    now = int(time.time())
    try:
        with db:
            db.execute("BEGIN IMMEDIATE")
            row = db.execute("SELECT topic FROM topics WHERE topic=?", (topic,)).fetchone()
            if not row:
                raise SystemExit(f"unknown topic: {topic}")
            db.execute(
                "UPDATE topics SET state=?, rounds=rounds+1, attempts=attempts+1,"
                " commit_sha=COALESCE(?,commit_sha), reason=COALESCE(?,reason),"
                " lease_owner=NULL, lease_until=0, updated=? WHERE topic=?",
                (state, commit, reason, now, topic),
            )
            db.execute("UPDATE variants SET state=?, updated=? WHERE topic=?", (state, now, topic))
            try:
                rq.note(db, "state-persistent", topic, None,
                        {"state": state, "commit": commit}, now=now)
            except Exception:
                pass
    finally:
        db.close()


def _write_task(topic: str, extra: dict | None) -> None:
    path = STATE_DIR / f"task-{topic}.json"
    rec: dict = {"id": topic}
    if path.exists():
        try:
            loaded = json.loads(path.read_text(encoding="utf-8"))
            if isinstance(loaded, dict):
                rec = loaded
                rec.setdefault("id", topic)
        except Exception:
            pass
    if extra:
        rec.update(extra)
    _atomic(path, json.dumps(rec, ensure_ascii=False, indent=1) + "\n")


def cmd_snapshot(_args) -> int:
    manifest = snapshot()
    print(json.dumps({k: manifest[k] for k in
                      ("generated_at", "expected_topics", "counts", "digest")},
                     ensure_ascii=False))
    return 0


def cmd_status(args) -> int:
    result = validate()
    if args.json:
        print(json.dumps(result, ensure_ascii=False))
    else:
        print(f"ok={result['ok']} expected={result['expected_topics']} counts={result['counts']}")
        print(f"outstanding={len(result['outstanding'])} actionable={len(result['actionable'])} "
              f"external={len(result['external_blockers'])}")
        for problem in result["problems"]:
            print(f"problem: {problem}")
    return 0 if result["ok"] or args.json else 1


def check_commit(sha: str) -> str | None:
    """Return an error message unless sha names a commit that exists in this repository."""
    if not isinstance(sha, str) or not re.fullmatch(r"[0-9a-fA-F]{7,40}", sha.strip()):
        return "commit must be a 7-40 character hex git sha"
    proc = subprocess.run(["git", "-C", str(ROOT), "cat-file", "-e", f"{sha.strip()}^{{commit}}"],
                          capture_output=True, text=True)
    if proc.returncode != 0:
        return f"commit {sha} does not exist in {ROOT} (verify the sha with git log)"
    return None


def cmd_complete(args) -> int:
    error = check_commit(args.commit)
    if error:
        print(json.dumps({"error": error, "topic": args.topic, "status": "rejected"}))
        return 2
    _record_queue(args.topic, "committed", commit=args.commit.strip(), reason=args.reason)
    manifest = snapshot()
    print(json.dumps({"topic": args.topic, "status": "completed", "commit": args.commit,
                      "counts": manifest["counts"], "outstanding": len(manifest["outstanding"])}))
    return 0


def cmd_blocker(args) -> int:
    _record_queue(args.topic, "blocked", commit=None, reason=args.cause[:600])
    _write_task(args.topic, {"blocker": {"kind": args.kind, "cause": args.cause,
                                        "required_action": args.action, "recorded_at": _now()}})
    manifest = snapshot()
    print(json.dumps({"topic": args.topic, "status": "blocked", "blocker_kind": args.kind,
                      "actionable": len(manifest["actionable"]),
                      "external": len(manifest["external_blockers"])}))
    return 0


def cmd_reopen(args) -> int:
    _record_queue(args.topic, "partial", commit=None, reason=args.reason)
    path = STATE_DIR / f"task-{args.topic}.json"
    if path.exists():
        try:
            rec = json.loads(path.read_text(encoding="utf-8"))
            rec.pop("blocker", None)
            _atomic(path, json.dumps(rec, ensure_ascii=False, indent=1) + "\n")
        except Exception:
            pass
    snapshot()
    print(json.dumps({"topic": args.topic, "status": "needs-review"}))
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("snapshot").set_defaults(func=cmd_snapshot)
    st = sub.add_parser("status")
    st.add_argument("--json", action="store_true")
    st.set_defaults(func=cmd_status)
    done = sub.add_parser("complete")
    done.add_argument("topic")
    done.add_argument("--commit", required=True)
    done.add_argument("--reason", required=True)
    done.set_defaults(func=cmd_complete)
    blk = sub.add_parser("blocker")
    blk.add_argument("topic")
    blk.add_argument("--cause", required=True)
    blk.add_argument("--action", required=True)
    blk.add_argument("--kind", default="external", choices=["external", "internal"])
    blk.set_defaults(func=cmd_blocker)
    reo = sub.add_parser("reopen")
    reo.add_argument("topic")
    reo.add_argument("--reason", required=True)
    reo.set_defaults(func=cmd_reopen)
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
