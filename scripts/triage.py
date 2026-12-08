"""Read-only recovery routing; never authorize retries, adoption or seal changes."""
import contextlib
import re
from collections import Counter
from pathlib import Path
from . import queue_db
from .core import STATE, Blocked, read

RULES = (
    ("auth_failure", ("pi authentication/permission failure",), "STOP_AND_FIX_PROVIDER", None),
    ("repair_budget", ("repair budget exhausted",), "INSPECT_EXHAUSTED_CHECKPOINT", "retry --repair"),
    ("existing_assets", ("existing unpromoted assets", "existing note without known seal", "existing edition "), "INSPECT_EXISTING", "inspect-existing"),
    ("seal_mismatch", ("completed bundle slots differ", "original seal mismatch", "sealed bundle changed"), "PROTECT_ASSETS_AND_INSPECT", "inspect-existing"),
    ("review_protocol", ("malformed model review output",), "CHECK_MODEL_PROTOCOL", None),
    ("math_review", ("bilingual math reviewer blocked",), "INSPECT_MATH_REVIEW", "inspect"),
)
ACTIVE = {"RUNNING", "GENERATING", "RENDERING", "REVIEWING", "REPAIRING", "PROMOTING"}

def classify(error):
    """Use explicit legacy prefixes, not arbitrary substrings or raw provider text."""
    error = (error or "").strip().lower()
    for code, prefixes, action, command in RULES:
        if error.startswith(prefixes):
            return code, action, command
    return "unknown", "MANUAL_INSPECTION", "inspect"

def evidence(row, state):
    key, fp = row["key"], row["fingerprint"]
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9-]*", key) or not re.fullmatch(r"[0-9a-f]{64}", fp):
        return {"state": "INVALID_IDENTITY"}
    state = Path(state)
    work = state / "work" / key / fp
    paths = [state, state / "work", work.parent, work, work / "checkpoint.json", work / "seal.json"]
    if any(p.is_symlink() for p in paths):
        return {"state": "UNSAFE_PATH"}
    cp = work / "checkpoint.json"
    result = {"state": "OBSERVED", "checkpoint_present": cp.is_file(),
              "seal_present": (work / "seal.json").is_file()}
    if cp.is_file():
        try:
            doc = read(cp)
            if isinstance(doc, dict) and type(doc.get("round")) is int and doc["round"] >= 0:
                result.update(round=doc["round"], draft_present=any(isinstance(doc.get(k), dict) and set(doc[k]) == {"zh-CN", "en"} for k in ("candidate", "previous")))
                feedback = doc.get("feedback")
                if isinstance(feedback, dict) and feedback.get("gate") in {"schema", "math", "visual", "communication", "render", "render_or_consistency", "content", "output_length", "patch"}:
                    result["gate"] = feedback["gate"]
            else:
                result["checkpoint_invalid"] = True
        except (OSError, ValueError, TypeError):
            result["checkpoint_invalid"] = True
    return result

def report(conn, topic=None, *, state=STATE):
    rows = [dict(r) for r in conn.execute("SELECT key,fingerprint,status,error FROM jobs ORDER BY key")]
    selected = [r for r in rows if r["status"] in {"BLOCKED", "FAILED"} and (topic is None or r["key"] == topic)]
    if topic is not None and not any(r["key"] == topic for r in rows):
        raise Blocked("topic absent from local queue")
    active = sum(r["status"] in ACTIVE for r in rows)
    items = []
    for row in selected:
        code, action, command = classify(row["error"])
        ev = evidence(row, state)
        items.append({"topic_id": row["key"], "status": row["status"], "category": code,
                      "recommended_review": action, "command_hint": command,
                      "evidence": ev, "execution_authorized": False})
    return {"schema_version": 1, "read_only": True, "active_jobs": active,
            "snapshot": "SQLite snapshot; filesystem evidence may change during production",
            "counts": dict(sorted(Counter(x["category"] for x in items).items())),
            "provider_blocked": any(classify(r["error"])[0] == "auth_failure" for r in rows if r["status"] in {"BLOCKED", "FAILED"}),
            "items": items,
            "limitations": ["No seal authenticity or mathematical approval inferred.", "Stop the controller and revalidate evidence before any recovery action."]}

def inspect(topic=None):
    with contextlib.closing(queue_db.connect_readonly()) as conn:
        return report(conn, topic)
