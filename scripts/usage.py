"""Credential-free local call/usage ledger. Never stores prompts, thinking or raw logs."""
from __future__ import annotations
import json, os, threading, time
from pathlib import Path
from .core import STATE, safe_usage

_LOCK=threading.Lock()

def ledger_path(path=None):
    return Path(path) if path is not None else STATE/"usage-events.jsonl"

def record(*, key, role, outcome, call_id, usage=None, error_type=None, path=None):
    """Append one sanitized ledger row. This local file is ignored by Git."""
    row={"at":time.time(),"key":key,"role":role,"outcome":outcome,"call_id":call_id,
         "usage":safe_usage(usage or {})}
    if error_type: row["error_type"]=str(error_type)[:80]
    target=ledger_path(path); target.parent.mkdir(parents=True,exist_ok=True)
    line=json.dumps(row,ensure_ascii=False,separators=(",",":"))+"\n"
    with _LOCK:
        with target.open("a",encoding="utf-8") as f:
            f.write(line); f.flush(); os.fsync(f.fileno())

def summary(keys=None, path=None, *, since=None):
    """Aggregate call counts and reported token usage for selected topic keys."""
    wanted=set(keys) if keys is not None else None
    counts={"calls":0,"by_role":{},"by_outcome":{}}; usage={}
    failed_length=0; unknown_usage=0
    target=ledger_path(path)
    if not target.is_file(): return {**counts,"failed_length":0,"usage":usage,"usage_unknown":0}
    for line in target.read_text(encoding="utf-8",errors="replace").splitlines():
        try: row=json.loads(line)
        except json.JSONDecodeError: continue
        if not isinstance(row,dict) or (wanted is not None and row.get("key") not in wanted): continue
        if since is not None and (type(row.get("at")) not in (int,float) or row["at"]<since): continue
        counts["calls"]+=1
        role=str(row.get("role","unknown")); outcome=str(row.get("outcome","unknown"))
        counts["by_role"][role]=counts["by_role"].get(role,0)+1
        counts["by_outcome"][outcome]=counts["by_outcome"].get(outcome,0)+1
        if outcome=="failed_length": failed_length+=1
        u=safe_usage(row.get("usage") or {})
        if not u: unknown_usage+=1
        for k,v in u.items(): usage[k]=usage.get(k,0)+v
    return {**counts,"failed_length":failed_length,"usage":usage,"usage_unknown":unknown_usage}
