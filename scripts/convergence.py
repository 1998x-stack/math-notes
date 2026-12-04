"""Immutable rejection snapshots and bounded progress tracking (not a proof)."""
from .core import atomic_json,digest,read,Blocked

def record_failure(work,candidate,feedback,round_index):
    folder=work/"candidate-history"
    key=digest(candidate)
    # Stable identity is independent of timestamps and display ordering.
    diagnostic=feedback.get("diagnostics",{})
    issues=diagnostic.get("issues",[])
    if not issues:issues=(feedback.get("review") or {}).get("issues",[])
    if not issues:issues=[{"gate":feedback.get("gate"),"message":feedback.get("error","")}]
    ids=sorted({digest({k:v for k,v in item.items() if k in ("gate","edition","severity","page","path","message","validator")}) for item in issues})
    path=folder/(str(round_index)+"-"+key+".json")
    entry={"candidate_hash":key,"round":round_index,"issue_ids":ids,"feedback":feedback,"candidate":candidate}
    if path.exists():
        if read(path)!=entry:raise Blocked("candidate history collision")
    else:atomic_json(path,entry)
    history=sorted((read(p) for p in folder.glob("*.json")),key=lambda x:x["round"])
    previous=[x for x in history if x["round"]<round_index]
    score=lambda x:(sum(i.get("severity")=="P0" for i in x["feedback"].get("review",{}).get("issues",[])),len(x["issue_ids"]),x["round"])
    best=min(history,key=score)
    old=set(previous[-1]["issue_ids"]) if previous else set()
    current=set(ids)
    repeated=any(x["candidate_hash"]==key and x["issue_ids"]==ids for x in previous)
    summary={"current_candidate":key,"best_candidate":best["candidate_hash"],"best_round":best["round"],
             "resolved":sorted(old-current),"introduced":sorted(current-old),"persistent":sorted(current&old),
             "repeated_candidate":repeated,"assessment":"heuristic, not approval"}
    atomic_json(work/"convergence.json",summary)
    atomic_json(work/"best-candidate.json",best["candidate"])
    return summary
