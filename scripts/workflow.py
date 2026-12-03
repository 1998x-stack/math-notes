"""One topic, one edition, bounded generate/render/review/repair loop."""
import json, re, shutil, subprocess, sys
from pathlib import Path
from .core import (ROOT,HERE,STATE,SKILL,Blocked,Retryable,read,sha,atomic_json,
                   guard_dest,inventory,promote,skill_digest)
from .queue_db import update

def run_tool(cmd,timeout):
    try:
        p=subprocess.run(cmd,cwd=SKILL,capture_output=True,text=True,encoding="utf-8",errors="replace",timeout=timeout)
    except subprocess.TimeoutExpired as e: raise Retryable("Skill subprocess timeout") from e
    if p.returncode: raise ValueError((p.stdout+"\n"+p.stderr)[-12000:])
    return p.stdout

def validate_deck(deck,packet):
    import jsonschema
    jsonschema.Draft202012Validator(read(SKILL/"assets/content.schema.json")).validate(deck)
    for k,v in packet["routing"].items():
        if deck.get(k)!=v: raise ValueError("explicit routing mismatch: "+k)
    return deck

def check_assets(out):
    from PIL import Image
    m=read(out/"png/manifest.json")
    if m.get("status")!="PASS" or m.get("source")!="note.html": raise ValueError("export manifest not PASS")
    cards=read(out/"content.json")["cards"]
    files=m.get("files",[])
    names=[f"card-{i:02d}.png" for i in range(1,len(cards)+1)]
    if [f.get("name") for f in files]!=names: raise ValueError("wrong manifest page order/count")
    if [p.get("page") for p in m.get("pages",[])]!=list(range(1,len(cards)+1)) or any(p.get("errors") for p in m["pages"]): raise ValueError("failed audit")
    scale=m.get("scale")
    if scale not in (1,2) or (m.get("width"),m.get("height"))!=(1080*scale,1440*scale): raise ValueError("manifest dimensions")
    actual=sorted(p.name for p in (out/"png").iterdir() if p.name!="manifest.json")
    if actual!=names: raise ValueError("extra or missing PNG")
    for f in files:
        p=out/"png"/f["name"]
        if p.is_symlink() or sha(p)!=f["sha256"]: raise ValueError("PNG hash mismatch")
        with Image.open(p) as im:
            if im.format!="PNG" or im.size!=(m["width"],m["height"]): raise ValueError("invalid PNG dimensions")
            im.verify()
    return [out/"png"/n for n in names]

def render(deck,packet,out,c):
    if out.exists(): shutil.rmtree(out)
    out.mkdir(parents=True)
    validate_deck(deck,packet)
    atomic_json(out/"content.json",deck)
    for script,args in (
        ("communication.py",[out/"content.json"]),
        ("build.py",[out/"content.json","--out",out/"note.html"]),
        ("export.py",[out/"note.html","--out",out/"png","--scale",str(c["scale"])]),
    ):
        run_tool([sys.executable,str(SKILL/"scripts"/script),*map(str,args)],c["render_timeout"])
    return check_assets(out)

def check_review(r,pages,visual=False):
    if r.get("verdict") not in ("pass","needs_fix","blocked"): raise Retryable("malformed review verdict")
    issues=r.get("issues"); evidence=r.get("evidence")
    if not isinstance(issues,list) or not isinstance(evidence,list) or any(not isinstance(x,str) or not x.strip() for x in evidence):
        raise Retryable("malformed review evidence")
    for x in issues:
        if not isinstance(x,dict) or type(x.get("page")) is not int or not 0<=x["page"]<=pages or x.get("severity") not in ("P0","P1") or not isinstance(x.get("message"),str) or not x["message"].strip():
            raise Retryable("malformed review issue")
    if r["verdict"]=="pass" and (issues or not evidence): raise Retryable("unsupported pass")
    if r["verdict"]=="needs_fix" and not issues: raise Retryable("review needs_fix without actionable issues")
    if visual and r["verdict"]=="pass" and r.get("seen_pages")!=list(range(1,pages+1)):
        raise Blocked("visual reviewer did not attest to every page")
    return r

def review_visual(pi,packet,deck,pages,work):
    from PIL import Image
    # Full size and phone-size in one session per page, avoiding provider image-count limits.
    results=[]
    for i,p in enumerate(pages,1):
        thumb=work/f"phone-{i:02d}.png"
        with Image.open(p) as im:
            im.thumbnail((360,480))
            im.save(thumb)
        r=pi.call("review_visual",{"task":packet,"card":deck["cards"][i-1],"page_mapping":[i],
                   "instruction":"Inspect this one page only; seen_pages must be ["+str(i)+"] (global page index)."},
                  work/"logs",[p,thumb])
        # Validate global page numbers and attestation separately for per-page review.
        r=check_review(r,len(pages))
        if r["verdict"]=="pass" and r.get("seen_pages")!=[i]: raise Blocked("visual reviewer missing page "+str(i))
        results.append(r)
    verdict="blocked" if any(r["verdict"]=="blocked" for r in results) else "needs_fix" if any(r["verdict"]=="needs_fix" for r in results) else "pass"
    return {"verdict":verdict,"issues":[x for r in results for x in r["issues"]],
            "evidence":[x for r in results for x in r["evidence"]],"pages":results}

def execute(conn,packet,c,pi):
    key=packet["key"]; dest=guard_dest(packet)
    work=STATE/"work"/key.replace(":","__")/packet["fingerprint"]
    work.mkdir(parents=True,exist_ok=True)
    out=work/"ready"; seal=work/"seal.json"; cp=work/"checkpoint.json"
    if skill_digest()!=packet["skill_hash"]: raise Blocked("Skill or prompts changed since planning")
    if seal.exists():
        if inventory(out)!=read(seal): raise Blocked("sealed artifacts changed")
        check_assets(out)
        update(conn,key,"PROMOTING")
        promote(packet,out)
        return "VERIFIED" if c["visual"]=="agent" else "MANUAL_REVIEW"
    # Existing edition is protected; only a sealed promotion may resume partial writes.
    if any(p.name!=".gitkeep" for p in dest.iterdir()):
        raise Blocked("edition already contains files; no overwrite")
    state=read(cp) if cp.exists() else {"round":0,"candidate":None,"feedback":None}
    while state["round"]<=c["repair_rounds"]:
        candidate=state.get("candidate")
        if candidate is None:
            update(conn,key,"REPAIRING" if state["round"] else "GENERATING")
            candidate=pi.call("generate",{"task":packet,"previous":state.get("previous"),
                                          "feedback":state.get("feedback")},work/"logs")
            if "blocked" in candidate: raise Blocked(str(candidate["blocked"])[:2000])
            state["candidate"]=candidate; atomic_json(cp,state)
        update(conn,key,"RENDERING")
        try:
            pages=render(candidate,packet,out,c)
        except (ValueError,KeyError,TypeError) as e:
            feedback={"gate":"render","error":str(e)}
        except Exception as e:
            # jsonschema validation errors are not infrastructure errors.
            import jsonschema
            if isinstance(e,jsonschema.ValidationError): feedback={"gate":"schema","error":e.message}
            else: raise
        else:
            update(conn,key,"REVIEWING")
            math=check_review(pi.call("review_math",{"task":packet,"deck":candidate},work/"logs"),len(pages))
            atomic_json(work/"math-review.json",math)
            if math["verdict"]=="blocked": raise Blocked("math reviewer blocked; see review JSON")
            if math["verdict"]=="needs_fix": feedback={"gate":"math","review":math}
            else:
                visual=review_visual(pi,packet,candidate,pages,work) if c["visual"]=="agent" else {"verdict":"pending","issues":[],"evidence":["NOT_RUN: human visual review required"]}
                atomic_json(work/"visual-review.json",visual)
                if visual["verdict"]=="blocked": raise Blocked("visual reviewer blocked; see review JSON")
                if visual["verdict"]=="needs_fix": feedback={"gate":"visual","review":visual}
                else:
                    if skill_digest()!=packet["skill_hash"]: raise Blocked("Skill changed during generation")
                    q=packet["routing"]
                    # Existing publication schema only has pass/pending, no machine-only status.
                    # Never misrepresent automated review as human editorial approval.
                    (out/"review.md").write_text(
                        "# Automated review (human final approval NOT_RUN)\n\n"
                        +"Topic: "+packet["topic_id"]+"\n\nFingerprint: "+packet["fingerprint"]
                        +"\n\n## Independent math agent\n\n"+json.dumps(math,ensure_ascii=False,indent=2)
                        +"\n\n## Visual review\n\n"+json.dumps(visual,ensure_ascii=False,indent=2)
                        +"\n\n## Limits\n\nAgent review is not a human proof or platform test. "
                        +"All publication review fields remain pending until an editor confirms them.\n",
                        encoding="utf-8")
                    import re
                    version=re.search(r"version:\s*['\"]?([0-9.]+)",(SKILL/"SKILL.md").read_text(encoding="utf-8"))
                    if not version: raise Blocked("Skill version missing")
                    atomic_json(out/"publication.json",{"schema_version":1,"topic_id":packet["topic_id"],
                      "variant":packet["variant"],"title":candidate["title"],"platform":q["platform"],
                      "language":q["language"],"status":"reviewing","skill_version":version.group(1),
                      "review":{"math":"pending","visual":"pending","evidence":"review.md"}})
                    import jsonschema
                    jsonschema.Draft202012Validator(read(ROOT/"schemas/publication.schema.json")).validate(read(out/"publication.json"))
                    check_assets(out); atomic_json(seal,inventory(out))
                    update(conn,key,"PROMOTING")
                    promote(packet,out)
                    return "VERIFIED" if c["visual"]=="agent" else "MANUAL_REVIEW"
        state={"round":state["round"]+1,"candidate":None,"previous":candidate,"feedback":feedback}
        atomic_json(cp,state)
    raise Blocked("repair budget exhausted; see checkpoint and logs")
