#!/usr/bin/env python3
"""Read-only, per-topic diagnostics of pinned remote historical recovery candidates.
No database, seals, notes, model calls, or production job status changes.
"""
import argparse,json,re,sys,tempfile
from collections import Counter
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools.audit_backlog_html import audit_history
from tools.catalog import load,note_dir,LANGUAGE_SLOTS,PLATFORM_SLOTS
from scripts.core import config,plan,digest,read,Blocked,InfraFailure
from scripts.diagnostics import diagnose
SNAPSHOT=ROOT/"data/research/2026-12-08/blocked-audit-candidates.json"

def event_path(topic,event):
    if not event:return None
    fp,call=event.get("fingerprint"),event.get("call_id")
    if not isinstance(fp,str) or not re.fullmatch(r"[0-9a-f]{64}",fp) or not isinstance(call,str) or not re.fullmatch(r"[0-9a-f]{32}",call):return None
    p=ROOT/"scripts/audit"/topic/fp/(call+".json")
    if p.is_symlink() or not p.is_file():return None
    return p.relative_to(ROOT).as_posix()

def summarize_checks(report):
    return [{"gate":x.get("gate"),"edition":x.get("edition"),"status":x.get("status")} for x in report.get("checks",[])]

def summarize_issues(report):
    result=[]
    for x in report.get("issues",[]):
        # No model-generated free text or raw provider output exported.
        row={k:x[k] for k in ("gate","edition","page","code","path","validator","metric","measured","allowed","excess_px") if k in x}
        result.append(row)
    return result

def inspect_one(item,topic,packet,events,c,work):
    k=item["topic_id"];result={**item,"title":topic["title"],"local_queue":"UNKNOWN",
        "independent_review_current_candidate":"NOT_RUN","execution_authorized":False}
    folder=note_dir(topic)
    slots=sum((folder/l/p/"publication.json").is_file() for l in LANGUAGE_SLOTS for p in PLATFORM_SLOTS)
    result["remote_publication_files"]=slots
    if slots:
        result["status"]="EXISTING_ASSETS_PROTECTED"
        return result
    generation=next((e for e in reversed(events) if e.get("role")=="generate"),None)
    review=next((e for e in reversed(events) if e.get("role")=="review_math"),None)
    result["last_generation_receipt"]=event_path(k,generation)
    result["last_review_receipt"]=event_path(k,review)
    rr=(review or {}).get("result")
    rr=rr if isinstance(rr,dict) else {}
    result["last_review_verdict"]=rr.get("verdict")
    result["historical_issue_pages"]=[{"page":i.get("page"),"severity":i.get("severity")} for i in rr.get("issues",[]) if isinstance(i,dict)] if isinstance(rr.get("issues"),list) else []
    result["review_binding"]="UNVERIFIED: historical review input digest alone does not bind the current candidate without the original packet"
    if not generation or not result["last_generation_receipt"]:
        result["status"]="MISSING_GENERATION_RECEIPT";return result
    result["generation_outcome"]=generation.get("outcome")
    if generation.get("outcome")!="completed":
        result["status"]="GENERATION_FAILED_NO_CURRENT_DRAFT";return result
    bundle=generation.get("result")
    if not isinstance(bundle,dict) or set(bundle)!={"zh-CN","en"}:
        result["status"]="NO_RETAINED_FULL_BILINGUAL_DRAFT";return result
    if generation.get("output_sha256")!=digest(bundle):
        result["status"]="GENERATION_HASH_MISMATCH";return result
    result["candidate_sha256"]=digest(bundle)
    # Original candidate unchanged: do not normalize routing, modify content,
    # or silently fall back to an earlier successful candidate.
    try:
        feedback=diagnose(bundle,packet,work,c)
        path=work/"diagnostics"/digest(bundle)/"report.json"
        if not path.is_file():raise ValueError("missing diagnostic report")
        report=read(path)
        result["checks"]=summarize_checks(report)
        result["issues"]=summarize_issues(report)
        result["advisory_count"]=len(report.get("advisories",[]))
        result["status"]="CURRENT_DETERMINISTIC_FAILURE" if feedback is not None else "DETERMINISTIC_PASS_REVIEW_REQUIRED"
    except Exception as e:
        # Capture per-topic infrastructure/unexpected failures without pretending
        # the mathematical candidate was tested or leaking error strings.
        result["status"]="DIAGNOSTIC_ERROR"
        result["error_type"]=type(e).__name__
    return result

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output",type=Path,required=True)
    p.add_argument("--topic")
    p.add_argument("--shard",type=int,default=0)
    p.add_argument("--shards",type=int,default=1)
    a=p.parse_args()
    if not 0<=a.shard<a.shards<=16:p.error("invalid shard")
    items=read(SNAPSHOT)["items"]
    if len(items)!=132 or len({x["topic_id"] for x in items})!=132:raise ValueError("historical inventory changed")
    if a.topic:
        items=[x for x in items if x["topic_id"]==a.topic]
        if len(items)!=1:p.error("topic absent from pinned historical inventory")
    else:items=items[a.shard::a.shards]
    c=config();c["diagnostic_browser"]=True
    topics={x["id"]:x for x in load()}
    packets={x["key"]:x for x in plan(c)}
    history,malformed=audit_history()
    results=[]
    with tempfile.TemporaryDirectory(prefix="blocked-candidate-audit-") as tmp:
        work=Path(tmp)
        for item in items:
            k=item["topic_id"]
            if k not in topics or k not in packets:
                result={**item,"status":"UNKNOWN_CATALOG_ID","execution_authorized":False}
            else:result=inspect_one(item,topics[k],packets[k],history.get(k,[]),c,work/k)
            results.append(result)
            print("CANDIDATE "+json.dumps({"topic_id":k,"status":result["status"],"checks":result.get("checks",[]),"issue_count":len(result.get("issues",[])),"historical_issues":result.get("historical_issue_pages",[])},ensure_ascii=False),flush=True)
    summary={"shard":a.shard,"shards":a.shards,"topics":len(results),"counts":dict(Counter(x["status"] for x in results)),
             "malformed_audit_records":len(malformed),"local_queue":"UNKNOWN","scope":"Remote historical candidate only; Chromium draft diagnostics, not PNG export, mathematical proof, seal verification or repair authorization."}
    a.output.parent.mkdir(parents=True,exist_ok=True)
    a.output.write_text(json.dumps({"schema_version":1,"summary":summary,"items":results},ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print("CANDIDATE_AUDIT "+json.dumps(summary),flush=True)
if __name__=="__main__":main()
