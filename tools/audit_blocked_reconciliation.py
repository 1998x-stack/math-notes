#!/usr/bin/env python3
"""Reconcile every identifiable historical BLOCKED and remote audit-only risk.
Read-only; report live queue unavailable unless local SQLite is explicitly inspected.
"""
import argparse,json,sys
from collections import Counter
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools.audit_backlog_html import audit_history,topic_audit,history_summary
from tools.catalog import load,note_dir,LANGUAGE_SLOTS,PLATFORM_SLOTS

def read(p):return json.loads(p.read_text(encoding="utf-8"))
def run():
    rows={x["id"]:x for x in load()}
    known={}
    for x in read(ROOT/"data/research/2026-12-04/blocked-13/evidence.json"):
        known.setdefault(x["key"],[]).append("historical_gate:"+str(x.get("final_gate")))
    for k in read(ROOT/"tools/primary-blocked-nine-decks.json"):known.setdefault(k,[]).append("historical_nine")
    for x in read(ROOT/"data/production-blocked.json")["blocked"]:known.setdefault(x["topic_id"],[]).append("committed_snapshot")
    events,bad=audit_history()
    items=[]
    for k in sorted(set(known)|set(events)|set(rows)):
        if k not in rows:
            items.append({"topic_id":k,"state":"UNKNOWN_CATALOG_ID","historical_sources":known.get(k,[])})
            continue
        folder=note_dir(rows[k])
        slots=sum((folder/l/p/"publication.json").is_file() for l in LANGUAGE_SLOTS for p in PLATFORM_SLOTS)
        if k not in known and slots==6:continue
        if k not in known and k not in events and slots==0:continue
        last=history_summary(events.get(k,[]))
        # No raw errors, user prompts, provider outputs or review prose exported.
        audit=topic_audit(rows[k],True)
        n=audit["complete_editions"]
        state="COMPLETE_REMOTE_ASSETS" if n==6 and not audit["findings"] else "PARTIAL_OR_DEFECTIVE" if slots or audit["findings"] else "NO_REMOTE_ASSETS"
        items.append({"topic_id":k,"title":rows[k]["title"],"historical_sources":known.get(k,[]),"state":state,"complete_editions":n,
            "finding_count":len(audit["findings"]),"last_audit_role":last["last_call"]["role"] if last else None,
            "last_audit_outcome":last["last_call"]["outcome"] if last else None,
            "last_math_verdict":last["last_math_verdict"] if last else None,
            "live_queue_status":"UNKNOWN","independent_review":"NOT_RUN"})
    return {"schema_version":1,"known_historical_ids":len(known),"historical_audit_topics":len(events),"malformed_audit_count":len(bad),
            "historical_counts":dict(Counter(x["state"] for x in items if x["topic_id"] in known)),
            "all_risk_counts":dict(Counter(x["state"] for x in items)),
            "items":items,"limitations":"Remote asset verification and historical evidence only, not current BLOCKED queue. No seal authenticity or independent mathematical approval inferred."}
if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
    report=run()
    a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print("BLOCKED_RECONCILIATION "+json.dumps({k:v for k,v in report.items() if k!="items"},ensure_ascii=False),flush=True)
    for row in report["items"]:print(row["topic_id"],row["state"],row["complete_editions"] if "complete_editions" in row else "-",row.get("last_math_verdict"),flush=True)
