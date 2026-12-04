"""Prepare historical BLOCKED repair proposals; never mutate queue, seals or notes.

Requires an idle production controller and the original local checkpoint.
Historical patch files are untrusted proposals, not math approval. Even a
deterministic PASS must be followed by a fresh independent math review.
"""
import argparse,json,sqlite3
from pathlib import Path
from .core import ROOT,STATE,Blocked,config,plan,read,digest,atomic_json,edition_packets,guard_dest
from .bundle import resolve_generation
from .checkpoint_migration import compatible
from .diagnostics import diagnose
from .cli import controller_lock

RESEARCH=ROOT/"data/research/2026-12-04/blocked-13"
def build_proposal(row,snapshot,checkpoint,ops,current):
    if row["status"]!="BLOCKED" or "repair budget exhausted" not in (row["error"] or ""):
        raise Blocked("not a repair-budget BLOCKED job")
    key=row["key"]
    if key!=snapshot["key"]:
        raise Blocked("historical snapshot topic differs")
    old=json.loads(row["packet"])
    if old["key"]!=key or old["fingerprint"]!=row["fingerprint"] or digest({k:v for k,v in old.items() if k!="fingerprint"})!=old["fingerprint"]:
        raise Blocked("invalid original packet fingerprint")
    if not compatible(old,current):
        raise Blocked("source/routing/runtime/destination changed")
    if Path(snapshot["work_dir"]).name!=row["fingerprint"] or checkpoint.get("round")!=snapshot["round"] or checkpoint.get("feedback")!=snapshot["final_feedback"] or checkpoint.get("candidate") is not None:
        raise Blocked("checkpoint no longer matches the research snapshot")
    previous=checkpoint.get("previous")
    if not isinstance(previous,dict) or set(previous)!={"zh-CN","en"}:
        raise Blocked("missing bilingual draft")
    candidate=resolve_generation({"patch":ops},previous,checkpoint["feedback"])
    return candidate,digest(previous)

def prepare(row,snapshot,c):
    key=row["key"];current=plan(c,key)[0]
    for ep in edition_packets(current):
        if any(p.name!=".gitkeep" for p in guard_dest(ep).iterdir()):
            raise Blocked("existing assets protected; use lifecycle inspection instead")
    if not isinstance(row["fingerprint"],str) or len(row["fingerprint"])!=64 or any(x not in "0123456789abcdef" for x in row["fingerprint"]):
        raise Blocked("invalid fingerprint")
    work=STATE/"work"/key/row["fingerprint"];cp=work/"checkpoint.json"
    if any(p.is_symlink() for p in (STATE,STATE/"work",work.parent,work,cp)) or not cp.is_file() or (work/"seal.json").exists():
        raise Blocked("checkpoint missing, unsafe or already sealed")
    candidate,base_hash=build_proposal(row,snapshot,read(cp),read(RESEARCH/"patches"/(key+".json")),current)
    out=STATE/"repair-proposals"/key/digest(candidate)
    if any(p.is_symlink() for p in (STATE/"repair-proposals",out.parent,out)):
        raise Blocked("unsafe proposal destination")
    # Diagnose with current runtime, never treat a disabled browser as PASS.
    if not c.get("diagnostic_browser",True):raise Blocked("draft browser diagnostics must be enabled")
    feedback=diagnose(candidate,current,out,c)
    atomic_json(out/"candidate.json",candidate)
    p0=any(x.get("severity")=="P0" for x in (snapshot["final_feedback"].get("review") or {}).get("issues",[]))
    result={"topic":key,"original_fingerprint":row["fingerprint"],"original_candidate_hash":base_hash,
            "candidate_hash":digest(candidate),"snapshot_has_candidate_hash":False,
            "candidate_path":str(out/"candidate.json"),"diagnostics":"PASS" if feedback is None else "FAIL",
            "feedback":feedback,"historical_p0":p0,"math_review":"NOT_RUN","queue_mutated":False,
            "next":"manual review required" if p0 or feedback else "inspect proposed diff; explicit retry --repair --candidate then run the topic"}
    atomic_json(out/"proposal.json",result)
    return result

def main():
    p=argparse.ArgumentParser(description=__doc__)
    g=p.add_mutually_exclusive_group(required=True)
    g.add_argument("--topic");g.add_argument("--all",action="store_true")
    p.add_argument("--config",type=Path)
    a=p.parse_args()
    snapshots={x["key"]:x for x in read(RESEARCH/"evidence.json")}
    if a.topic and a.topic not in snapshots:p.error("topic is not in the historical research snapshot")
    selected=[a.topic] if a.topic else sorted(snapshots)
    c=config(a.config)
    results=[]
    with controller_lock():
        db=STATE/"jobs.sqlite3"
        if not db.is_file() or db.is_symlink():raise Blocked("local queue unavailable")
        with sqlite3.connect(db.resolve().as_uri()+"?mode=ro",uri=True) as conn:
            conn.row_factory=sqlite3.Row
            for key in selected:
                row=conn.execute("SELECT * FROM jobs WHERE key=?",(key,)).fetchone()
                if row is None:results.append({"topic":key,"status":"NOT_FOUND"});continue
                try:results.append(prepare(dict(row),snapshots[key],c))
                except (Blocked,ValueError,KeyError,TypeError,OSError) as e:
                    results.append({"topic":key,"status":"REFUSED","reason":str(e)[:500]})
    print(json.dumps(results,ensure_ascii=False,indent=2))
    return int(any(x.get("diagnostics")!="PASS" or x.get("historical_p0") for x in results))
if __name__=="__main__":raise SystemExit(main())
