"""SQLite owns mission state. JSON and Markdown in the runtime directory are disposable."""

from __future__ import annotations

import fcntl
import hashlib
import json
import os
import tempfile
import time
import uuid
from collections import Counter
from contextlib import contextmanager
from pathlib import Path

from tools import repair_queue

VERSION = 1
PHASES = ("PREPARE", "STAGE", "VERIFY", "APPLY", "COMMIT", "RECEIPT", "FINALIZE")


def encode(data):
    return json.dumps(data, sort_keys=True, ensure_ascii=False, allow_nan=False)


def digest(data):
    return hashlib.sha256(
        data if isinstance(data, bytes) else encode(data).encode()
    ).hexdigest()


def require(ok, message):
    if not ok:
        raise ValueError(message)


def atomic(path: Path, data: bytes):
    path.parent.mkdir(parents=True, exist_ok=True)
    require(path.resolve() == path.absolute(), f"linked destination {path}")
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as f:
        temp = Path(f.name)
        try:
            if path.exists():
                os.fchmod(f.fileno(), path.stat().st_mode & 0o777)
            f.write(data)
            f.flush()
            os.fsync(f.fileno())
            os.replace(temp, path)
            fd = os.open(path.parent, os.O_RDONLY)
            try:
                os.fsync(fd)
            finally:
                os.close(fd)
        finally:
            temp.unlink(missing_ok=True)


def project(path, data):
    raw = (json.dumps(data, ensure_ascii=False, indent=1) + "\n").encode()
    if not path.exists() or path.read_bytes() != raw:
        atomic(path, raw)


def migrate(db):
    # Separate version key. Never commandeer SQLite user_version from the production queue.
    version = repair_queue.meta(db, "snowball.schema")
    if version:
        require(version == str(VERSION), "unsupported snowball schema")
        return
    db.executescript("""
    BEGIN IMMEDIATE;
    CREATE TABLE sb_tasks (
        topic TEXT PRIMARY KEY, ordinal INTEGER UNIQUE NOT NULL, legacy INTEGER NOT NULL,
        state TEXT NOT NULL DEFAULT 'pending', attempts INTEGER NOT NULL DEFAULT 0,
        receipt TEXT, reason TEXT, retry INTEGER DEFAULT 0);
    CREATE TABLE sb_operations (
        op TEXT PRIMARY KEY, topic TEXT REFERENCES sb_tasks, phase TEXT NOT NULL,
        data TEXT NOT NULL, active INTEGER UNIQUE CHECK(active IS NULL OR active=1));
    CREATE TABLE sb_events (
        seq INTEGER PRIMARY KEY, ts INTEGER NOT NULL, op TEXT, kind TEXT NOT NULL, detail TEXT NOT NULL);
    CREATE TRIGGER sb_no_edit BEFORE UPDATE ON sb_events BEGIN SELECT RAISE(ABORT,'append only'); END;
    CREATE TRIGGER sb_no_delete BEFORE DELETE ON sb_events BEGIN SELECT RAISE(ABORT,'append only'); END;
    CREATE TRIGGER sb_keep BEFORE DELETE ON sb_tasks BEGIN SELECT RAISE(ABORT,'frozen'); END;
    CREATE TRIGGER sb_freeze BEFORE UPDATE OF topic,ordinal,legacy ON sb_tasks
        BEGIN SELECT RAISE(ABORT,'frozen'); END;
    INSERT INTO meta VALUES ('snowball.schema','1');
    COMMIT;
    """)


class Journal:
    def __init__(self, queue: Path, out: Path):
        self.queue, self.out = queue, out

    def __enter__(self):
        require(
            (self.queue / repair_queue.DB_NAME).is_file(), "missing production queue"
        )
        self.lock = (self.queue / "controller.lock").open("a")
        try:
            fcntl.flock(self.lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            require(
                not (self.queue / "pending.json").exists(), "unfinished legacy publish"
            )
            self.db = repair_queue.connect(self.queue)
            self.db.execute("PRAGMA synchronous=FULL")
            self.db.execute("PRAGMA foreign_keys=ON")
            require(
                self.db.execute("PRAGMA quick_check").fetchone()[0] == "ok",
                "queue damaged",
            )
            require(
                not self.db.execute(
                    "SELECT 1 FROM topics WHERE lease_owner IS NOT NULL"
                ).fetchone(),
                "legacy lease requires reconciliation",
            )
            migrate(self.db)
            self.owner = str(uuid.uuid4())
            with self.db:
                self.db.execute("BEGIN IMMEDIATE")
                repair_queue.meta(self.db, "snowball.owner", self.owner)
            return self
        except BaseException:
            self.__exit__()
            raise

    def __exit__(self, *args):
        if hasattr(self, "db"):
            self.db.close()
        self.lock.close()

    def fence(self):
        require(
            not self.lock.closed
            and repair_queue.meta(self.db, "snowball.owner") == self.owner,
            "stale writer",
        )

    @contextmanager
    def tx(self):
        with self.db:
            self.db.execute("BEGIN IMMEDIATE")
            self.fence()
            yield
            repair_queue.meta(self.db, "snowball.heartbeat", str(int(time.time())))

    def event(self, kind, op=None, **detail):
        self.db.execute(
            "INSERT INTO sb_events(ts,op,kind,detail) VALUES(?,?,?,?)",
            (int(time.time()), op, kind, encode(detail)),
        )

    def seed(self, ids, branch, base, expected=1138):
        ids = list(ids)
        legacy = {r[0] for r in self.db.execute("SELECT topic FROM topics")}
        require(len(ids) == len(set(ids)) == expected, "inventory count or duplicate")
        require(legacy <= set(ids), f"orphan repair IDs {sorted(legacy - set(ids))}")
        with self.tx():
            manifest = repair_queue.meta(self.db, "snowball.inventory")
            if manifest is None:
                require(
                    not self.db.execute("SELECT 1 FROM sb_tasks").fetchone(),
                    "lost inventory",
                )
                self.db.executemany(
                    "INSERT INTO sb_tasks(topic,ordinal,legacy) VALUES(?,?,?)",
                    ((t, n, t in legacy) for n, t in enumerate(ids)),
                )
                manifest = encode(
                    dict(
                        base=base,
                        branch=branch,
                        ids=ids,
                        digest=digest(ids),
                        catalog_only=[t for t in ids if t not in legacy],
                    )
                )
                repair_queue.meta(self.db, "snowball.inventory", manifest)
                self.event("inventory", count=len(ids), digest=digest(ids))
            m = json.loads(manifest)
            actual = [
                r[0]
                for r in self.db.execute("SELECT topic FROM sb_tasks ORDER BY ordinal")
            ]
            require(
                branch == m["branch"]
                and actual == m["ids"]
                and digest(actual) == m["digest"]
                and set(ids) == set(actual),
                "branch or inventory drift",
            )
            self.inventory = m

    def active(self):
        row = self.db.execute(
            "SELECT data FROM sb_operations WHERE active=1"
        ).fetchone()
        return json.loads(row[0]) if row else None

    def next(self):
        # Earliest eligible primary and regression alternate, preserving order within each.
        flip = repair_queue.meta(self.db, "snowball.last") == "primary"
        row = self.db.execute(
            """SELECT topic FROM sb_tasks WHERE state IN ('pending','regression')
            OR (state='blocked' AND retry>0 AND retry<=?)
            ORDER BY (state='regression')=? DESC, ordinal LIMIT 1""",
            (int(time.time()), flip),
        ).fetchone()
        return row[0] if row else None

    def start(self, topic, **data):
        with self.tx():
            require(not self.active() and topic == self.next(), "not next")
            state = self.db.execute(
                "SELECT state FROM sb_tasks WHERE topic=?", (topic,)
            ).fetchone()[0]
            lane = "regression" if state == "regression" else "primary"
            data.update(topic=topic, op=uuid.uuid4().hex, phase="PREPARE", lane=lane)
            self.db.execute(
                "INSERT INTO sb_operations VALUES(?,?,?,?,1)",
                (data["op"], topic, "PREPARE", encode(data)),
            )
            self.db.execute(
                "UPDATE sb_tasks SET attempts=attempts+1 WHERE topic=?", (topic,)
            )
            repair_queue.meta(self.db, "snowball.last", lane)
            self.event("PREPARE", data["op"], topic=topic, lane=lane)
        return data

    def advance(self, old, phase, **updates):
        require(PHASES.index(phase) == PHASES.index(old["phase"]) + 1, "phase order")
        data = dict(old, phase=phase, **updates)
        final = phase == "FINALIZE"
        with self.tx():
            require(self.active() == old, "stale operation")
            self.db.execute(
                "UPDATE sb_operations SET phase=?,data=?,active=? WHERE op=?",
                (phase, encode(data), None if final else 1, old["op"]),
            )
            if final:
                require(
                    data.get("sha") and data.get("evidence") and data.get("output"),
                    "missing receipt",
                )
                self.db.execute(
                    "UPDATE sb_tasks SET state='verified',receipt=?,reason=NULL,retry=0 WHERE topic=?",
                    (old["op"], old["topic"]),
                )
            self.event(phase, old["op"], topic=old["topic"], sha=data.get("sha"))
        return data

    def block(self, old, reason, retry=0, evidence=None):
        with self.tx():
            require(
                self.active() == old and old["phase"] in PHASES[:3],
                "reconcile applied work first",
            )
            self.db.execute(
                "UPDATE sb_operations SET phase='BLOCKED',active=NULL,data=? WHERE op=?",
                (
                    encode(
                        dict(old, phase="BLOCKED", reason=reason, diagnostics=evidence)
                    ),
                    old["op"],
                ),
            )
            self.db.execute(
                "UPDATE sb_tasks SET state='blocked',reason=?,retry=? WHERE topic=?",
                (reason, retry, old["topic"]),
            )
            self.event(
                "BLOCKED", old["op"], topic=old["topic"], reason=reason, retry=retry
            )

    def defer_preflight(self, topic, reason, retry):
        """Preserve an uncommitted topic without delaying other inspections."""
        with self.tx():
            require(not self.active() and self.next() == topic, "not an idle preflight")
            self.db.execute(
                "UPDATE sb_tasks SET state='blocked',reason=?,retry=?,attempts=attempts+1 WHERE topic=?",
                (reason, retry, topic),
            )
            self.event("preflight-blocked", topic=topic, reason=reason, retry=retry)

    def invalidate(self, topic, reason):
        with self.tx():
            require(
                self.db.execute(
                    """UPDATE sb_tasks SET state='regression',reason=?
                    WHERE topic=? AND state IN ('verified','blocked')""",
                    (reason, topic),
                ).rowcount,
                "not eligible",
            )
            self.event("invalidate", topic=topic, reason=reason)

    def receipts(self):
        for row in self.db.execute("""SELECT data FROM sb_operations JOIN sb_tasks ON op=receipt
                                      WHERE state='verified' ORDER BY ordinal"""):
            yield json.loads(row[0])

    def snapshot(self):
        self.fence()
        out = self.out
        rows = [
            dict(r) for r in self.db.execute("SELECT * FROM sb_tasks ORDER BY ordinal")
        ]
        active = self.active()
        events = [
            dict(r, detail=json.loads(r["detail"]))
            for r in self.db.execute("SELECT * FROM sb_events ORDER BY seq")
        ]
        receipts = list(self.receipts())
        blocked = [r for r in rows if r["state"] == "blocked"]
        stale = [r for r in rows if r["receipt"] and r["state"] != "verified"]
        current = {d["topic"]: d for d in receipts}
        findings = {}
        for row in self.db.execute(
            "SELECT data FROM sb_operations WHERE phase IN ('FINALIZE','BLOCKED') ORDER BY rowid"
        ):
            d = json.loads(row[0])
            evidence = d.get("evidence") or d.get("diagnostics") or {}
            status = (
                "current"
                if current.get(d["topic"], {}).get("op") == d["op"]
                else "historical"
                if d.get("sha")
                else "unverified"
            )
            if status == "unverified":
                project(out / "evidence" / d["topic"] / (d["op"] + ".json"), d)
            for g in evidence.get("audit", {}).get("findings", []):
                key = digest(
                    [g[k].casefold().strip() for k in ("cause", "invariant", "scope")]
                )
                findings.setdefault(key, []).append(
                    dict(
                        g,
                        topic=d["topic"],
                        sha=d.get("sha"),
                        op=d["op"],
                        status=status,
                        id=g.get("id") or ("SB-" + key[:16]),
                    )
                )
        counts = Counter(r["state"] for r in rows)
        report = dict(
            schema=VERSION,
            total=len(rows),
            pending=counts["pending"],
            verified=len(receipts),
            initially_verified=sum(bool(r["receipt"]) for r in rows),
            stale=len(stale),
            audited=len(
                {
                    r[0]
                    for r in self.db.execute(
                        "SELECT topic FROM sb_operations WHERE phase='FINALIZE' OR json_extract(data,'$.diagnostics.audit') IS NOT NULL"
                    )
                }
            ),
            unchanged=sum(not d["changed"] for d in receipts),
            unresolved=len(blocked),
            regression=counts["regression"],
            unique_findings=len(findings),
            current_findings=sum(
                any(g["status"] == "current" for g in group)
                for group in findings.values()
            ),
            verified_regressions=sum(d["lane"] == "regression" for d in receipts),
            evidence_only=sum(
                d["evidence"]["audit"].get("lesson_outcome") == "clean"
                for d in receipts
            ),
            needs_decision=[
                r["topic"] for r in rows if r["state"] != "verified" and r["reason"]
            ],
            next_action=(
                active["phase"] + " " + active["topic"]
                if active
                else "PREPARE " + self.next()
                if self.next()
                else "review blockers"
                if blocked
                else "independent final audit"
            ),
            duplicates=sum(len(v) - 1 for v in findings.values()),
            failures=sum(e["kind"] == "failure" for e in events),
            last_event=events[-1],
            heartbeat=int(repair_queue.meta(self.db, "snowball.heartbeat") or 0),
            current={k: active[k] for k in ("topic", "phase", "op")}
            if active
            else None,
            next=active["topic"] if active else self.next(),
            final_audit="outstanding",
        )
        project(out / "manifest.json", self.inventory)
        project(out / "blocked.json", blocked)
        project(
            out / "regression_queue.json",
            [r for r in rows if r["state"] == "regression"],
        )
        project(out / "gotchas.json", findings)
        for r in rows:
            if r["attempts"]:
                t = r["topic"]
                project(
                    out / "tasks" / f"{t}.json",
                    dict(
                        r,
                        current=report["current"]
                        if active and active["topic"] == t
                        else None,
                    ),
                )
                if t in current:
                    project(out / "evidence" / t / "receipt.json", current[t])
        atomic(out / "events.jsonl", "".join(encode(e) + "\n" for e in events).encode())
        report["progress"] = digest(
            [(r["topic"], r["state"], r["receipt"]) for r in rows]
        )
        project(out / "loop.json", report)
        atomic(
            out / "audit-summary.md",
            (
                "# Snowball V2\n\n"
                + "".join(f"- {k} — {v}\n" for k, v in report.items())
            ).encode(),
        )
        project(out / "checkpoint.json", report)
        return report
