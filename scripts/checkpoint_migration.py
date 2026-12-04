"""Checkpoint migration eligibility; never import stale review/render caches."""
import re
from .core import Blocked, digest, read

def compatible(old,current):
    def strip(p):
        result={k:v for k,v in p.items() if k not in ("skill_hash","fingerprint")}
        # Diagnostic browser is a preflight setting only. Legacy packets lack
        # it; carrying their untrusted source draft is safe because every gate
        # is rerun and no review/render cache is migrated.
        if isinstance(result.get("runtime"),dict):
            result["runtime"]={k:v for k,v in result["runtime"].items() if k!="diagnostic_browser"}
        return result
    return strip(old)==strip(current)

def checkpoint_state(before,*,renew=False,candidate=None):
    if not isinstance(before,dict) or type(before.get("round")) is not int or before["round"]<0:
        raise Blocked("invalid checkpoint")
    previous=before.get("previous")
    active=before.get("candidate")
    feedback=before.get("feedback")
    for draft in (previous,active):
        if draft is not None and (not isinstance(draft,dict) or set(draft)!={"zh-CN","en"}):
            raise Blocked("invalid bilingual checkpoint draft")
    if renew:
        # A failed first generation may have no usable previous; an explicit renewal
        # may start fresh, but no automatic fresh generation is inferred.
        from uuid import uuid4
        return {"round":0,"candidate":candidate,"previous":previous,"feedback":feedback,"repair_epoch":uuid4().hex}
    state={"round":before["round"],"candidate":active,"previous":previous,"feedback":feedback}
    for k in ("repair_epoch","stop_reason"):
        if k in before:state[k]=before[k]
    return state

def preserve_on_sync(row):
    # Keep exhausted jobs terminal and recoverable; never silently renew a budget.
    return row["status"]=="BLOCKED" and "repair budget exhausted" in (row["error"] or "")
