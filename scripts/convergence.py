"""Immutable rejection snapshots and bounded progress tracking (not a proof)."""
from .core import atomic_json,digest,read,Blocked

def record_failure(work,candidate,feedback,round_index,epoch="initial"):
    import re
    if not isinstance(epoch,str) or not re.fullmatch(r"initial|[0-9a-f]{32}",epoch):
        raise Blocked("invalid convergence epoch")
    folder=work/"candidate-history"/epoch
    key=digest(candidate)
    # Stable identity is independent of timestamps and display ordering.
    diagnostic=feedback.get("diagnostics",{})
    issues=diagnostic.get("issues",[])
    if not issues:issues=(feedback.get("review") or {}).get("issues",[])
    if not issues:issues=[{"gate":feedback.get("gate"),"message":feedback.get("error","")}]
    # A typed issue code describes identity; prose and measurements describe
    # the current occurrence. Untyped legacy issues retain their old identity.
    def identity(item):
        keys=("gate","edition","page","path","validator","code","card_id","element") if item.get("code") else ("gate","edition","severity","page","path","message","validator")
        return digest({k:item[k] for k in keys if k in item})
    ids=sorted({identity(item) for item in issues})
    path=folder/(str(round_index)+"-"+key+".json")
    entry={"candidate_hash":key,"round":round_index,"issue_ids":ids,"feedback":feedback,"candidate":candidate}
    if path.exists():
        if read(path)!=entry:raise Blocked("candidate history collision")
    else:atomic_json(path,entry)
    history=sorted((read(p) for p in folder.glob("*.json")),key=lambda x:x["round"])
    previous=[x for x in history if x["round"]<round_index]
    def score(x):
        fb=x["feedback"]
        entries=(fb.get("diagnostics") or {}).get("issues") or (fb.get("review") or {}).get("issues") or []
        return (sum(i.get("severity")=="P0" for i in entries),len(x["issue_ids"]),x["round"])
    best=min(history,key=score)
    old=set(previous[-1]["issue_ids"]) if previous else set()
    current=set(ids)
    repeated=any(x["candidate_hash"]==key and x["issue_ids"]==ids for x in previous)
    # A conservative plateau trigger: three distinct rejected candidates
    # with exactly the same nonempty issue set. New issues never count as progress.
    last=[*previous[-2:],entry]
    stagnant=len(last)==3 and bool(ids) and all(x["issue_ids"]==ids for x in last) and len({x["candidate_hash"] for x in last})==3
    summary={"repair_epoch":epoch,"current_candidate":key,"best_candidate":best["candidate_hash"],"best_round":best["round"],
             "resolved":sorted(old-current),"introduced":sorted(current-old),"persistent":sorted(current&old),
             "repeated_candidate":repeated,"stagnant_issues":stagnant,"assessment":"heuristic, not approval"}
    atomic_json(work/"convergence.json",summary)
    atomic_json(work/"best-candidate.json",best["candidate"])
    return summary
