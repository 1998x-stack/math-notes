"""Read-only recovery routing; never authorize retries, adoption or seal changes."""
import contextlib
import json
import re
from collections import Counter
from pathlib import Path
from . import queue_db
from .core import STATE, Blocked, read, digest, edition_packets, guard_dest, inventory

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

def evidence(row, state, repair_rounds=None):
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
                result["active_candidate_present"]=doc.get("candidate") is not None
                result["feedback_present"]=isinstance(doc.get("feedback"),dict)
                result["convergence_stopped"]=doc.get("stop_reason") in {"repeated_candidate","stagnant_issues"}
                if repair_rounds is not None:result["budget_exhausted"]=doc["round"]>repair_rounds or result["convergence_stopped"]
                feedback = doc.get("feedback")
                if isinstance(feedback, dict) and feedback.get("gate") in {"schema", "math", "visual", "communication", "render", "render_or_consistency", "content", "output_length", "patch"}:
                    result["gate"] = feedback["gate"]
            else:
                result["checkpoint_invalid"] = True
        except (OSError, ValueError, TypeError):
            result["checkpoint_invalid"] = True
    result["slots"]="UNKNOWN"
    result["seal_match"]="NOT_CHECKED"
    try:
        packet=json.loads(row["packet"])
        if packet["key"]!=key or packet["topic_id"]!=key or packet["fingerprint"]!=fp or digest({k:v for k,v in packet.items() if k!="fingerprint"})!=fp:
            raise Blocked("invalid packet")
        editions=edition_packets(packet)
        slots={ep["variant"]:inventory(guard_dest(ep),ignore_gitkeep=True) for ep in editions}
        result["nonempty_slots"]=sum(bool(x) for x in slots.values())
        result["slots"]="EMPTY" if not any(slots.values()) else "ALL_NONEMPTY" if all(slots.values()) else "PARTIAL"
        if result["seal_present"]:
            seal=read(work/"seal.json")
            ready=work/"ready"
            if ready.is_symlink():raise Blocked("unsafe ready")
            result["seal_match"]="MATCH" if seal==slots else "MISMATCH"
            if isinstance(seal,dict) and set(seal)==set(slots) and all(isinstance(v,dict) and {"content.json","note.html","review.md","publication.json","png/manifest.json"}<=v.keys() and any(n.endswith(".png") for n in v) for v in seal.values()):
                for ep in editions:
                    target=ready/ep["variant"]
                    if target.is_symlink():raise Blocked("unsafe ready edition")
                result["ready_match"]="MATCH" if {ep["variant"]:inventory(ready/ep["variant"]) for ep in editions}==seal else "MISMATCH"
            else:result["ready_match"]="INVALID_SEAL"
    except (Blocked,KeyError,ValueError,OSError,TypeError):
        result["asset_evidence_incomplete"]=True
    return result

def eligibility(code,ev):
    if ev.get("state")!="OBSERVED":
        return "REFUSE_UNSAFE_EVIDENCE"
    if code=="auth_failure":return "PROVIDER_REPAIR_REQUIRED"
    if code=="repair_budget":
        if ev.get("seal_present") or ev.get("slots") in {"ALL_NONEMPTY","PARTIAL"}:return "PROTECT_ASSETS"
        if ev.get("slots")=="EMPTY" and ev.get("budget_exhausted") and ev.get("draft_present") and ev.get("feedback_present") and not ev.get("active_candidate_present") and not ev.get("asset_evidence_incomplete"):
            return "REPAIR_CANDIDATE_REVALIDATE_CURRENT_PACKET"
        return "INSPECT_CHECKPOINT"
    if code in {"existing_assets","seal_mismatch"}:
        if ev.get("seal_match")=="MATCH" and ev.get("ready_match")=="MATCH" and not ev.get("asset_evidence_incomplete"):
            return "RECOVER_KNOWN_SEAL_CANDIDATE"
        return "MANUAL_ASSET_INSPECTION"
    return "MANUAL_REVIEW"

def report(conn, topic=None, *, state=STATE, repair_rounds=None):
    rows = [dict(r) for r in conn.execute("SELECT key,fingerprint,status,error,packet FROM jobs ORDER BY key")]
    selected = [r for r in rows if r["status"] in {"BLOCKED", "FAILED"} and (topic is None or r["key"] == topic)]
    if topic is not None and not any(r["key"] == topic for r in rows):
        raise Blocked("topic absent from local queue")
    active = sum(r["status"] in ACTIVE for r in rows)
    items = []
    for row in selected:
        code, action, command = classify(row["error"])
        ev = evidence(row, state,repair_rounds)
        items.append({"topic_id": row["key"], "status": row["status"], "category": code,
                      "recommended_review": action, "command_hint": command,
                      "evidence": ev, "eligibility":eligibility(code,ev), "execution_authorized": False})
    return {"schema_version": 1, "read_only": True, "active_jobs": active,
            "snapshot": "SQLite snapshot; filesystem evidence may change during production",
            "counts": dict(sorted(Counter(x["category"] for x in items).items())),
            "provider_blocked": any(classify(r["error"])[0] == "auth_failure" for r in rows if r["status"] in {"BLOCKED", "FAILED"}),
            "items": items,
            "limitations": ["No seal authenticity or mathematical approval inferred.", "Stop the controller and revalidate evidence before any recovery action."]}

def inspect(topic=None,repair_rounds=None):
    with contextlib.closing(queue_db.connect_readonly()) as conn:
        return report(conn, topic,repair_rounds=repair_rounds)
