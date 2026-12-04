"""Read-only wrapper around the Skill's advisory planner; browser audit is authoritative."""
import json,sys
from .core import SKILL,atomic_json

def report(deck,path,c):
    from .workflow import run_tool
    atomic_json(path,deck)
    raw=run_tool([sys.executable,str(SKILL/"scripts/layout_planner.py"),str(path)],c["render_timeout"])
    result=json.loads(raw)
    result["status"]="ADVISORY_ONLY"
    return result
