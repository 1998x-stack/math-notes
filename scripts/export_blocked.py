"""Export only safe, committed BLOCKED IDs from the real local queue (read-only)."""
import json, sqlite3
from datetime import datetime, timezone
from .queue_db import DB
from .core import atomic_json, ROOT

def main():
    path=ROOT/"data"/"production-blocked.json"
    previous=json.loads(path.read_text(encoding="utf-8"))
    if not DB.is_file():
        raise SystemExit("Local queue database does not exist; snapshot unchanged")
    with sqlite3.connect(DB.resolve().as_uri()+"?mode=ro",uri=True) as conn:
        rows=dict(conn.execute("SELECT key,status FROM jobs"))
    old={e["topic_id"]:e for e in previous["blocked"]}
    blocked={k:e for k,e in old.items() if k not in rows or rows[k] in {"BLOCKED","PENDING","RUNNING","GENERATING","RENDERING","REVIEWING","REPAIRING","PROMOTING","FAILED"}}
    for k,status in rows.items():
        if status=="BLOCKED":
            blocked.setdefault(k,{"topic_id":k,"reason":"本地生产队列 BLOCKED；详细错误保留在本地。"})
    atomic_json(path,{"schema_version":1,"source":"Local SQLite snapshot "+datetime.now(timezone.utc).isoformat(),"blocked":[blocked[k] for k in sorted(blocked)]})
    print(f"Exported {len(blocked)} known blocked topics; review and commit {path}")

if __name__=="__main__":
    main()
