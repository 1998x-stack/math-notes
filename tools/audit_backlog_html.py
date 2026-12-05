#!/usr/bin/env python3
"""Read-only per-topic audit of backlog HTML, asset integrity and historical failure signals.

Never infer local SQLite BLOCKED from remote audit events. Findings are candidates
for editorial review, not independent math/visual approval.
"""
import argparse
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))
from catalog import load, note_dir, LANGUAGE_SLOTS, PLATFORM_SLOTS, language_slot, variant_id
from validate_schema import publication_errors
from scripts.bundle import structural, mismatch_diagnostics
from scripts.workflow import check_assets, body_html_signature
from scripts.review_coverage import report as coverage_report

def read(path):
    return json.loads(path.read_text(encoding="utf-8"))

def audit_history():
    events = defaultdict(list)
    malformed = []
    for p in sorted((ROOT / "scripts/audit").glob("*/*/*.json")):
        try:
            event = read(p)
            if event.get("topic_id") != p.parent.parent.name:
                raise ValueError("topic/path mismatch")
            if not isinstance(event.get("completed_at"), str):
                raise ValueError("missing timestamp")
            events[event["topic_id"]].append(event)
        except (OSError, ValueError, TypeError, AttributeError) as e:
            malformed.append({"path": str(p.relative_to(ROOT)), "error": str(e)[:300]})
    for rows in events.values():
        rows.sort(key=lambda x: (x["completed_at"], str(x.get("call_id", ""))))
    return events, malformed

def history_summary(events):
    if not events:
        return None
    last = events[-1]
    review = next((x for x in reversed(events) if x.get("role") == "review_math"), None)
    result = review.get("result") if review else None
    result = result if isinstance(result, dict) else {}
    return {
        "event_count": len(events),
        "last_call": {k: last.get(k) for k in ("call_id", "role", "outcome", "completed_at", "fingerprint")},
        "last_math_verdict": result.get("verdict"),
        "last_math_issues": [
            {k: issue.get(k) for k in ("page", "severity", "message")}
            for issue in result.get("issues", []) if isinstance(issue, dict)
        ] if isinstance(result.get("issues"), list) else [],
        "historical_only": True,
    }

def topic_audit(topic, full_assets=False):
    folder = note_dir(topic)
    editions, findings, decks = [], [], {}
    for lang in LANGUAGE_SLOTS:
        signatures, sources = [], []
        for platform in PLATFORM_SLOTS:
            slot = folder / lang / platform
            row = {"language": lang, "platform": platform, "path": str(slot.relative_to(ROOT))}
            editions.append(row)
            if not (slot / "publication.json").is_file():
                row["state"] = "missing_publication"
                # Empty planned slot is normal; partial output is not.
                if any((slot / x).exists() for x in ("content.json", "note.html", "png/manifest.json")):
                    findings.append({"severity": "P0", "edition": row["path"], "issue": "partial assets without publication"})
                continue
            try:
                pub = read(slot / "publication.json")
                deck = read(slot / "content.json")
                manifest = read(slot / "png/manifest.json")
                errors = publication_errors(pub)
                if errors:
                    raise ValueError("publication schema: " + "; ".join(errors))
                if (pub["topic_id"] != topic["id"] or language_slot(pub["language"]) != lang
                    or pub["platform"] != platform or pub["variant"] != variant_id(platform, pub["language"])
                    or deck["platform"] != platform or language_slot(deck["language"]) != lang):
                    raise ValueError("edition identity mismatch")
                n = len(deck["cards"])
                names = [f"card-{i:02d}.png" for i in range(1, n + 1)]
                if (manifest.get("status") != "PASS" or [f["name"] for f in manifest["files"]] != names
                    or [p["page"] for p in manifest["pages"]] != list(range(1, n+1))
                    or any(p.get("errors") for p in manifest["pages"])):
                    raise ValueError("manifest page/count/status mismatch")
                if sorted(p.name for p in (slot/"png").glob("*.png")) != names:
                    raise ValueError("missing or extra PNG pages")
                if full_assets:
                    check_assets(slot)
                signatures.append(body_html_signature(slot, deck))
                sources.append({k:v for k,v in deck.items() if k != "platform"})
                decks.setdefault(lang, deck)
                row.update(state="structural_pass", cards=n, publication=pub["status"],
                           manifest_warnings=[{"page":p["page"],"warnings":p["warnings"]}
                                              for p in manifest["pages"] if p.get("warnings")])
            except (OSError, ValueError, KeyError, TypeError, AttributeError) as e:
                row["state"] = "defect"
                findings.append({"severity":"P0","edition":row["path"],"issue":str(e)[:500]})
        if len(signatures) == 3 and len(set(signatures)) != 1:
            findings.append({"severity":"P0","language":lang,"issue":"HTML platform drift outside footer/attribute"})
        if len(sources) == 3 and not all(x == sources[0] for x in sources):
            findings.append({"severity":"P0","language":lang,"issue":"source platform drift"})
    count = sum(e["state"] == "structural_pass" for e in editions)
    if 0 < count < 6:
        findings.append({"severity":"P0","issue":"incomplete six-edition group"})
    if set(decks) == {"zh-CN","en"}:
        a,b = (structural(decks[l]) for l in ("zh-CN","en"))
        if a != b:
            findings.append({"severity":"P0","issue":"bilingual structural drift",
                             "details":mismatch_diagnostics(a,b)})
        coverage = coverage_report(topic,decks)
    else:
        coverage = None
    return {"topic_id":topic["id"],"title":topic["title"],"editions":editions,
            "complete_editions":count,"findings":findings,"coverage_advisory":coverage,
            "editorial_math":"NOT_RUN","human_visual":"NOT_RUN"}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--full-assets", action="store_true", help="Verify actual PNG hash and decode for scoped topics")
    args = parser.parse_args()
    scope = read(ROOT/"tools/backlog-review-scope-2026-12-05.json")
    catalog = load()
    byid = {r["id"]:r for r in catalog}
    ids = scope["topic_ids"]
    if len(ids) != 244 or len(set(ids)) != len(ids) or set(ids)-set(byid):
        raise ValueError("invalid pinned review scope")
    events, malformed = audit_history()
    topics = []
    for rid in ids:
        result = topic_audit(byid[rid], args.full_assets)
        result["history"] = history_summary(events.get(rid,[]))
        topics.append(result)
        print(rid, result["complete_editions"], len(result["findings"]), flush=True)
    risk = []
    snapshot = read(ROOT/"data/production-blocked.json")
    for r in catalog:
        rid = r["id"]
        folder = note_dir(r)
        slots = sum((folder/l/p/"publication.json").is_file() for l in LANGUAGE_SLOTS for p in PLATFORM_SLOTS)
        if slots == 6:
            continue
        hist = history_summary(events.get(rid,[]))
        known = next((e for e in snapshot["blocked"] if e["topic_id"] == rid), None)
        if hist or known or slots:
            risk.append({"topic_id":rid,"publication_files":slots,"snapshot_record":known,
                         "history":hist,"status":"NEEDS_LOCAL_RECONCILIATION"})
    summary = {"scope_topics":len(topics),"structural_pass_editions":sum(x["complete_editions"] for x in topics),
               "topics_with_findings":sum(bool(x["findings"]) for x in topics),
               "finding_counts":dict(Counter(f["severity"] for x in topics for f in x["findings"])),
               "historical_risk_candidates":len(risk),"malformed_audit_records":len(malformed),
               "png_hash_decode_requested":args.full_assets}
    result = {"schema_version":1,"scope":scope,"summary":summary,"topics":topics,
              "potential_blocked":risk,"malformed_audit_records":malformed,
              "limitations":"Remote evidence is not the live queue. Static/structural checks and literal coverage do not certify math or visual quality."}
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(summary,ensure_ascii=False),flush=True)

if __name__ == "__main__":
    main()
