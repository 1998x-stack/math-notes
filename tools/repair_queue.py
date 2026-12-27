"""Durable, deduplicated, priority-ordered repair queue with leases and an append-only ledger.

One row per topic (topic_id is the primary key, so a topic can never be queued twice).
All state transitions are single SQLite transactions in WAL mode; any process can crash
between them without losing or duplicating a claim.
"""
from __future__ import annotations

import functools
import json
import sqlite3
import threading
import time
from pathlib import Path

DB_NAME = "queue.db"
# One process-wide write lock: SQLite allows a single writer, and the controller's two
# workers plus heartbeat threads share this module instead of fighting over the same file.
_LOCK = threading.RLock()


def locked(fn):
    @functools.wraps(fn)
    def wrapper(*args, **kwargs):
        with _LOCK:
            return fn(*args, **kwargs)
    return wrapper
LEASE_SECONDS = 3600
HEARTBEAT_SECONDS = 30
MAX_ATTEMPTS = 3

# Lower tier number = processed first. Mirrors the documented repair priority order.
TIERS = {
    1: "math-defect",
    2: "previously-blocked",
    3: "previously-partial",
    4: "refinement",
    5: "verification",
}

CLAIMABLE = {"pending", "blocked", "partial", "error", "unchanged", "committed"}
# A topic is claimable once per campaign round, plus bounded crash retries inside that round.
ELIGIBLE = ("state IN (%s) AND rounds < ? AND rounds < max_campaign AND attempts < ?"
            " AND lease_until <= ? AND next_eligible <= ?"
            % ",".join("?" * len(CLAIMABLE)))


def eligible_args(campaign_round, now):
    return (*sorted(CLAIMABLE), campaign_round, campaign_round * MAX_ATTEMPTS, now, now)
TERMINAL_HOLD = {"partial", "blocked", "error"}

SCHEMA = """
CREATE TABLE IF NOT EXISTS topics (
    topic TEXT PRIMARY KEY,
    tier INTEGER NOT NULL,
    priority INTEGER NOT NULL DEFAULT 0,
    state TEXT NOT NULL,
    rounds INTEGER NOT NULL DEFAULT 0,
    attempts INTEGER NOT NULL DEFAULT 0,
    worker INTEGER,
    max_campaign INTEGER NOT NULL DEFAULT 1,
    lease_owner TEXT,
    lease_until INTEGER NOT NULL DEFAULT 0,
    heartbeat INTEGER,
    next_eligible INTEGER NOT NULL DEFAULT 0,
    commit_sha TEXT,
    reason TEXT,
    evidence TEXT,
    issues TEXT,
    updated INTEGER NOT NULL
);
CREATE TABLE IF NOT EXISTS variants (
    topic TEXT NOT NULL,
    slot TEXT NOT NULL,
    state TEXT NOT NULL DEFAULT 'pending',
    fingerprint TEXT,
    updated INTEGER,
    PRIMARY KEY (topic, slot)
);
CREATE TABLE IF NOT EXISTS ledger (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    ts INTEGER NOT NULL,
    topic TEXT,
    worker INTEGER,
    kind TEXT NOT NULL,
    detail TEXT
);
CREATE TABLE IF NOT EXISTS meta (
    key TEXT PRIMARY KEY,
    value TEXT
);
CREATE INDEX IF NOT EXISTS topics_order ON topics(state, tier, priority, updated);
CREATE INDEX IF NOT EXISTS ledger_topic ON ledger(topic, id);
"""


@locked
def connect(state: Path) -> sqlite3.Connection:
    state = Path(state)
    state.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(state / DB_NAME, timeout=60, isolation_level=None, check_same_thread=False)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA journal_mode=WAL")
    db.execute("PRAGMA busy_timeout=60000")
    db.executescript(SCHEMA)
    return db


@locked
def readonly(state: Path) -> sqlite3.Connection:
    """Open an existing queue without creating or migrating anything."""
    path = Path(state) / DB_NAME
    if not path.exists():
        raise FileNotFoundError(path)
    db = sqlite3.connect(f"file:{path}?mode=ro", uri=True, timeout=30, check_same_thread=False)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA busy_timeout=30000")
    return db


@locked
def meta(db, key, value=None):
    if value is None:
        row = db.execute("SELECT value FROM meta WHERE key=?", (key,)).fetchone()
        return row["value"] if row else None
    db.execute("INSERT INTO meta(key,value) VALUES(?,?) ON CONFLICT(key) DO UPDATE SET value=excluded.value",
               (key, json.dumps(value) if not isinstance(value, str) else value))


@locked
def note(db, kind, topic=None, worker=None, detail=None, now=None):
    db.execute("INSERT INTO ledger(ts,topic,worker,kind,detail) VALUES(?,?,?,?,?)",
               (now or int(time.time()), topic, worker, kind,
                detail if isinstance(detail, str) or detail is None
                else json.dumps(detail, ensure_ascii=False)[:4000]))


@locked
def campaign(db) -> int:
    value = meta(db, "campaign")
    return int(value) if value else 0


def tier_for(legacy_state: str, math_defect: bool) -> int:
    """Priority tier from the historical state plus mathematical defect evidence."""
    if math_defect:
        return 1
    legacy_state = LEGACY.get(legacy_state, legacy_state)
    if legacy_state == "blocked":
        return 2
    if legacy_state in ("partial", "error"):
        return 3
    if legacy_state == "committed":
        return 4
    return 5


# Legacy progress records used the word "pushed" for a local commit; the pipeline never pushes.
LEGACY = {"pushed": "committed"}


@locked
def seed(db, snapshot: Path, progress_dir: Path, slots, math_defects=(), votes=None, now=None):
    """Idempotently seed every topic in the audit snapshot. Existing rows keep their history."""
    now = now or int(time.time())
    snapshot = Path(snapshot)
    if not snapshot.exists():
        raise FileNotFoundError(snapshot)
    items = [json.loads(line) for line in snapshot.read_text(encoding="utf-8").splitlines() if line.strip()]
    topics = [item["topic"] for item in items]
    if len(topics) != len(set(topics)):
        raise ValueError("snapshot contains duplicate topic ids")
    defects = set(math_defects)
    inserted = 0
    with db:
        db.execute("BEGIN IMMEDIATE")
        existing = {row["topic"] for row in db.execute("SELECT topic FROM topics")}
        if existing - set(topics):
            raise ValueError("queue contains topics outside snapshot")
        for item in items:
            topic = item["topic"]
            if topic in existing:
                # Never downgrade a live or finished row; only backfill missing evidence.
                db.execute("UPDATE topics SET issues=COALESCE(issues,?) WHERE topic=?",
                           (json.dumps(item.get("issues", {}), ensure_ascii=False), topic))
                continue
            legacy = {}
            path = Path(progress_dir) / f"{topic}.json"
            if path.exists():
                legacy = json.loads(path.read_text(encoding="utf-8"))
                if legacy.get("topic") != topic:
                    raise ValueError("mismatched progress ID")
            legacy_state = LEGACY.get(legacy.get("state"), legacy.get("state"))
            tier = tier_for(legacy.get("state", "pending"), topic in defects)
            state = legacy_state if legacy_state in {"committed", "unchanged", "partial", "blocked"} else "pending"
            evidence = {k: legacy[k] for k in ("reason", "math", "verification", "discarded",
                                               "prior_concerns", "error", "attempt") if k in legacy}
            db.execute(
                "INSERT INTO topics(topic,tier,priority,state,rounds,attempts,commit_sha,reason,evidence,"
                "issues,updated) VALUES(?,?,?,?,?,?,?,?,?,?,?)",
                (topic, tier, int(item.get("priority", 0)), state, 0, 0,
                 legacy.get("commit"), (legacy.get("reason") or legacy.get("error") or "")[:600] or None,
                 json.dumps(evidence, ensure_ascii=False) if evidence else None,
                 json.dumps(item.get("issues", {}), ensure_ascii=False), now))
            for slot in slots:
                db.execute("INSERT OR IGNORE INTO variants(topic,slot,state,updated) VALUES(?,?,?,?)",
                           (topic, slot, "pending", now))
            inserted += 1
        if meta(db, "campaign") is None:
            meta(db, "campaign", 1)
        if inserted:
            note(db, "seed", detail={"inserted": inserted, "topics": len(items)}, now=now)
    return inserted


@locked
def next_round(db, tiers=None, topics=None, states=None, now=None):
    """Open the next campaign round so every matching topic is claimable again exactly once.

    Selection uses the *current* state so a round never re-processes topics it already fixed
    (a legacy tier alone would re-claim topics committed in an earlier round).
    """
    now = now or int(time.time())
    with db:
        db.execute("BEGIN IMMEDIATE")
        current = campaign(db) + 1
        rows = db.execute("SELECT topic,tier,state,rounds,max_campaign FROM topics").fetchall()
        selected = [r["topic"] for r in rows
                    if (not tiers or r["tier"] in tiers) and (not topics or r["topic"] in topics)
                    and (not states or r["state"] in states)]
        if not selected:
            raise ValueError("no topic matches the requested round scope")
        if db.execute("SELECT 1 FROM topics WHERE state='claimed' LIMIT 1").fetchone():
            raise ValueError("cannot open a round while topics are leased")
        chosen = set(selected)
        # A round defines exactly what is claimable until the next round: close leftover
        # eligibility from an interrupted or narrower earlier round so already-finished
        # topics are not re-claimed.
        for row in rows:
            if row["topic"] not in chosen and row["max_campaign"] > row["rounds"]:
                db.execute("UPDATE topics SET max_campaign=?, updated=? WHERE topic=?",
                           (row["rounds"], now, row["topic"]))
        for topic in selected:
            db.execute("UPDATE topics SET next_eligible=0, max_campaign=?, updated=? WHERE topic=?",
                       (current, now, topic))
        meta(db, "campaign", current)
        note(db, "round", detail={"campaign": current, "tiers": sorted(tiers) if tiers else None,
                                  "states": sorted(states) if states else None,
                                  "topics": len(selected)}, now=now)
    return current, len(selected)


@locked
def claim(db, owner: str, worker: int = 0, now=None, topics=None):
    """Atomically claim the highest-priority eligible topic; None when the round is drained."""
    now = now or int(time.time())
    with db:
        db.execute("BEGIN IMMEDIATE")
        life = campaign(db)
        scope = ""
        extra = []
        if topics:
            scope = " AND topic IN (%s)" % ",".join("?" * len(topics))
            extra = list(topics)
        row = db.execute("SELECT * FROM topics WHERE " + ELIGIBLE + scope +
                         " ORDER BY tier, priority, updated LIMIT 1",
                         eligible_args(life, now) + tuple(extra)).fetchone()
        if row is None:
            return None
        db.execute("UPDATE topics SET state='claimed', lease_owner=?, lease_until=?, heartbeat=?,"
                   " worker=?, updated=? WHERE topic=? AND lease_until <= ?",
                   (owner, now + LEASE_SECONDS, now, worker, now, row["topic"], now))
        note(db, "claim", row["topic"], worker, {"tier": row["tier"], "round": life}, now=now)
    return dict(row)


@locked
def beat(db, topic: str, owner: str, now=None) -> bool:
    """Extend a lease. Returns False when the lease was lost (reclaimed by another worker)."""
    now = now or int(time.time())
    with db:
        db.execute("BEGIN IMMEDIATE")
        cur = db.execute("UPDATE topics SET lease_until=?, heartbeat=?, updated=? WHERE topic=? AND lease_owner=?"
                         " AND state='claimed' AND lease_until>?", (now + LEASE_SECONDS, now, now, topic, owner, now))
    return cur.rowcount == 1


@locked
def release(db, topic: str, owner: str, state: str, *, worker=None, commit=None, reason=None,
            evidence=None, rounds=None, attempts=None, backoff=0, now=None, variant_state=None):
    """Record a durable outcome and drop the lease. Clears or extends future eligibility."""
    now = now or int(time.time())
    with db:
        db.execute("BEGIN IMMEDIATE")
        row = db.execute("SELECT * FROM topics WHERE topic=?", (topic,)).fetchone()
        if row is None:
            raise KeyError(topic)
        if row["state"] != "claimed" or row["lease_owner"] != owner or row["lease_until"] <= now:
            raise RuntimeError(f"{topic}: lost repair lease")
        if state not in CLAIMABLE - {"pending"}:
            raise ValueError(f"invalid release state: {state}")
        merged = {}
        if row["evidence"]:
            try:
                merged = json.loads(row["evidence"])
            except ValueError:
                merged = {}
        if evidence:
            merged.update({k: v for k, v in evidence.items() if v is not None})
        db.execute(
            "UPDATE topics SET state=?, lease_owner=NULL, lease_until=0, commit_sha=COALESCE(?,commit_sha),"
            " reason=COALESCE(?,reason), evidence=?, rounds=?, attempts=?, next_eligible=?, updated=?"
            " WHERE topic=?",
            (state, commit, (reason or "")[:600] or None,
             json.dumps(merged, ensure_ascii=False) if merged else None,
             row["max_campaign"] if rounds is None else rounds,
             row["attempts"] + 1 if attempts is None else attempts,
             now + backoff, now, topic))
        if variant_state:
            db.execute("UPDATE variants SET state=?, updated=? WHERE topic=?", (variant_state, now, topic))
        note(db, "release", topic, worker, {"state": state, "commit": commit}, now=now)
    return merged


@locked
def reconcile_commit(db, topic, commit, record):
    """Only for a Git-verified journal during exclusive controller startup."""
    now = int(time.time())
    with db:
        db.execute("BEGIN IMMEDIATE")
        row = db.execute("SELECT * FROM topics WHERE topic=?", (topic,)).fetchone()
        if row and row["state"] == "committed" and row["commit_sha"] == commit:
            return
        if not row or row["state"] != "claimed":
            raise RuntimeError(f"{topic}: journal contradicts queue state")
        evidence = json.loads(row["evidence"] or "{}")
        evidence.update({k: v for k, v in record.items() if k not in ("path", "state", "topic")})
        db.execute("UPDATE topics SET state='committed', lease_owner=NULL, lease_until=0,"
                   " commit_sha=?, rounds=max_campaign, attempts=attempts+1, updated=?,"
                   " reason='recovered verified local commit', evidence=? WHERE topic=?",
                   (commit, now, json.dumps(evidence, ensure_ascii=False), topic))
        db.execute("UPDATE variants SET state='committed', updated=? WHERE topic=?", (now, topic))
        note(db, "release", topic, row["worker"],
             {"state": "committed", "commit": commit, "recovered": True}, now=now)


@locked
def reclaim(db, now=None, *, exclusive=False):
    """Return topics whose lease expired without a recorded outcome back to the queue."""
    now = now or int(time.time())
    with db:
        db.execute("BEGIN IMMEDIATE")
        # Only the startup path holding controller.lock may reclaim unexpired orphans.
        rows = db.execute("SELECT topic,worker,lease_owner,rounds,attempts FROM topics"
                          " WHERE state='claimed' AND (lease_until <= ? OR ?)", (now, exclusive)).fetchall()
        for row in rows:
            crashes = db.execute(
                "SELECT count(*) FROM ledger WHERE topic=? AND kind='lease-reclaimed' AND id>"
                "(SELECT COALESCE(max(id),0) FROM ledger WHERE kind='round')", (row["topic"],)
            ).fetchone()[0] + 1
            state = "error" if crashes >= MAX_ATTEMPTS else "pending"
            db.execute("UPDATE topics SET state=?, lease_owner=NULL, lease_until=0, attempts=attempts+1,"
                       " rounds=CASE WHEN ?='error' THEN max_campaign ELSE rounds END,"
                       " reason=?, updated=? WHERE topic=?",
                       (state, state, "stale lease reclaimed", now, row["topic"]))
            note(db, "lease-reclaimed", row["topic"], row["worker"],
                 {"owner": row["lease_owner"], "next": state, "crashes": crashes}, now=now)
    return [row["topic"] for row in rows]


@locked
def hold(db, topic: str, owner: str, worker=None, now=None):
    """Release a claim without consuming a round, e.g. on graceful shutdown."""
    now = now or int(time.time())
    with db:
        db.execute("BEGIN IMMEDIATE")
        cur = db.execute("UPDATE topics SET state='pending', lease_owner=NULL, lease_until=0, updated=?"
                         " WHERE topic=? AND state='claimed' AND lease_owner=? AND lease_until>?",
                         (now, topic, owner, now))
        if cur.rowcount:
            note(db, "hold", topic, worker, {"campaign": campaign(db)}, now=now)
        return bool(cur.rowcount)


@locked
def rows(db, states=None, tiers=None, limit=None, order="tier, priority, updated"):
    query = "SELECT * FROM topics"
    where, args = [], []
    if states:
        where.append("state IN (%s)" % ",".join("?" * len(states)))
        args += list(states)
    if tiers:
        where.append("tier IN (%s)" % ",".join("?" * len(tiers)))
        args += list(tiers)
    if where:
        query += " WHERE " + " AND ".join(where)
    query += " ORDER BY " + order
    if limit:
        query += " LIMIT ?"
        args.append(limit)
    return [dict(r) for r in db.execute(query, args)]


@locked
def stats(db, now=None):
    now = now or int(time.time())
    states = {r["state"]: r["n"] for r in db.execute("SELECT state, COUNT(*) n FROM topics GROUP BY state")}
    tiers = {r["tier"]: r["n"] for r in db.execute("SELECT tier, COUNT(*) n FROM topics GROUP BY tier")}
    total = sum(states.values())
    done = states.get("committed", 0) + states.get("unchanged", 0)
    held = sum(states.get(s, 0) for s in TERMINAL_HOLD)
    life = campaign(db)
    queued = db.execute("SELECT COUNT(*) n FROM topics WHERE " + ELIGIBLE,
                        eligible_args(life, now)).fetchone()["n"]
    retries = db.execute("SELECT COUNT(*) n FROM topics WHERE attempts > 1").fetchone()["n"]
    stalled = db.execute("SELECT COUNT(*) n FROM topics WHERE state='claimed' AND heartbeat IS NOT NULL"
                         " AND heartbeat < ?", (now - 900,)).fetchone()["n"]
    last = db.execute("SELECT MAX(ts) t FROM ledger").fetchone()["t"] or 0
    recovered = db.execute("SELECT COUNT(*) n FROM ledger WHERE kind='lease-reclaimed'").fetchone()["n"]
    since = now - 3600
    recent = db.execute("SELECT COUNT(*) n FROM ledger WHERE kind='release' AND ts >= ?", (since,)).fetchone()["n"]
    return dict(total=total, states=states, tiers=tiers, complete=done, needs_review=held,
                queued=queued, unstarted=states.get("pending", 0), campaign=life,
                retries=retries, recovered=recovered, released_last_hour=recent,
                stalled_leases=stalled, seconds_since_event=now - last if last else None,
                leased=states.get("claimed", 0), running=bool(states.get("claimed")),
                stop=None, pending_commit=None)


@locked
def recent_ledger(db, limit=60):
    return [dict(r) for r in db.execute(
        "SELECT ts,topic,worker,kind,detail FROM ledger ORDER BY id DESC LIMIT ?", (limit,))]
