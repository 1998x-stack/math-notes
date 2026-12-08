"""One topic: validate, review math, then render six editions; bounded repair loop."""
import json, re, shutil, subprocess, sys
from pathlib import Path
from .core import (ROOT,HERE,STATE,SKILL,Blocked,ContentFailure,InfraFailure,read,sha,atomic_json,
                   guard_dest,inventory,promote_bundle,assert_current,edition_packets,digest,check_stop)
from .queue_db import update
from .bundle import derive, validate_bundle, resolve_generation

class RenderFailure(ValueError):
    def __init__(self,message,details=None):
        super().__init__(message)
        self.details=details

FIELD_HINTS=("eyebrow","lead","takeaway","cue","goal","question_id","answer_to","purpose","title","blocks","layout")
MISSING_HINTS=(
    (r"missing observable goal",["goal"]),
    (r"first page must be an explicit cover/hook",["layout","purpose"]),
    (r"cover requires audience/level context",["eyebrow","lead"]),
    (r"explicit labelled takeaway/action required",["takeaway","cue"]),
    (r"explicit page purpose required",["purpose"]),
    (r"practice requires unique question_id",["question_id"]),
    (r"answer must refer to a previous unanswered practice",["answer_to"]),
    (r"practice must not identify itself as answer",["answer_to"]),
    (r"question_id only for practice",["question_id"]),
    (r"answer_to only for answer",["answer_to"]),
)

def parse_json_detail(text):
    text=(text or "").strip()
    if not text: return None
    try: value=json.loads(text)
    except (ValueError,TypeError): return None
    return value if isinstance(value,dict) else None

def run_tool(cmd,timeout):
    try:
        p=subprocess.run(cmd,cwd=SKILL,capture_output=True,text=True,encoding="utf-8",errors="replace",timeout=timeout,env={**__import__("os").environ,"PYTHONDONTWRITEBYTECODE":"1"})
    except subprocess.TimeoutExpired as e: raise InfraFailure("Skill subprocess timeout") from e
    if p.returncode:
        detail=(p.stdout+"\n"+p.stderr)[-12000:]
        if any(x in detail for x in ("ModuleNotFoundError","Executable doesn\x27t exist","TargetClosedError","BrowserType.launch","No space left on device")):
            raise InfraFailure("Skill runtime: "+detail)
        structured=parse_json_detail(p.stdout) or parse_json_detail(p.stderr)
        if structured is not None: raise RenderFailure("Skill tool returned structured failure",structured)
        raise RenderFailure("Skill tool failed: "+detail)
    return p.stdout

def _missing_fields(details):
    found=set()
    errors=details.get("errors") if isinstance(details,dict) else None
    if not isinstance(errors,list): errors=[]
    for message in errors:
        if not isinstance(message,str): continue
        for pattern,fields in MISSING_HINTS:
            if re.search(pattern,message,re.I): found.update(fields)
        for field in FIELD_HINTS:
            if re.search(r"(?<![A-Za-z0-9_])"+re.escape(field)+r"(?![A-Za-z0-9_])",message,re.I): found.add(field)
    return sorted(found)

def feedback_from_exception(e,edition=None):
    import jsonschema
    if isinstance(e,RenderFailure):
        feedback={"gate":"render","edition":edition,"details":e.details or {}, "error":str(e)[:2000]}
        missing=_missing_fields(e.details or {})
        if missing: feedback["missing_fields"]=missing
        return feedback
    if isinstance(e,jsonschema.ValidationError):
        return {"gate":"schema","edition":edition,"path":list(e.absolute_path),"message":e.message,"validator":e.validator}
    if isinstance(e,ContentFailure):
        feedback={"gate":e.gate,"edition":edition,"error":str(e)[:2000]}
        if e.usage: feedback["usage"]=e.usage
        return feedback
    return {"gate":"render_or_consistency","edition":edition,"error":str(e)[:4000]}

def validate_deck(deck,packet):
    import jsonschema
    jsonschema.Draft202012Validator(read(SKILL/"assets/content.schema.json")).validate(deck)
    for k,v in packet["routing"].items():
        if deck.get(k)!=v: raise ValueError("explicit routing mismatch: "+k)
    return deck

def communication_preflight(bundle, work, c):
    """Check both language decks without building HTML or exporting any PNG."""
    for language in ("zh-CN", "en"):
        source = work / "preflight" / (language + ".json")
        atomic_json(source, bundle[language])
        try:
            from .layout_preflight import report as layout_report
            try:
                atomic_json(work/"preflight"/(language+"-layout.json"),layout_report(bundle[language],source,c))
            except (RenderFailure,ValueError,KeyError,TypeError) as e:
                atomic_json(work/"preflight"/(language+"-layout.json"),{"status":"ADVISORY_UNAVAILABLE","reason":str(e)[:400]})
            run_tool([sys.executable, str(SKILL/"scripts"/"communication.py"), str(source)],
                     c["render_timeout"])
        except RenderFailure as e:
            feedback = feedback_from_exception(e, language)
            feedback["gate"] = "communication"
            return feedback
    return None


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
        try:
            run_tool([sys.executable,str(SKILL/"scripts"/script),*map(str,args)],c["render_timeout"])
        except RenderFailure as e:
            manifest=out/"png"/"manifest.json"
            if script=="export.py" and manifest.is_file():
                details=dict(e.details or {})
                details["pages"]=read(manifest).get("pages",[])
                raise RenderFailure(str(e),details) from e
            raise
    return check_assets(out)

def check_review(r,pages,visual=False):
    if not isinstance(r,dict): raise ContentFailure("review must be object")
    if r.get("verdict") not in ("pass","needs_fix","blocked"): raise ContentFailure("malformed review verdict")
    issues=r.get("issues"); evidence=r.get("evidence")
    if not isinstance(issues,list) or not isinstance(evidence,list) or any(not isinstance(x,str) or not x.strip() for x in evidence):
        raise ContentFailure("malformed review evidence")
    for x in issues:
        if not isinstance(x,dict) or type(x.get("page")) is not int or not 0<=x["page"]<=pages or x.get("severity") not in ("P0","P1") or not isinstance(x.get("message"),str) or not x["message"].strip():
            raise ContentFailure("malformed review issue")
    if r["verdict"]=="pass" and (issues or not evidence): raise ContentFailure("unsupported pass")
    if r["verdict"]=="needs_fix" and not issues: raise ContentFailure("review needs_fix without actionable issues")
    if visual and r["verdict"]=="pass" and r.get("seen_pages")!=list(range(1,pages+1)):
        raise Blocked("visual reviewer did not attest to every page")
    return r

def bounded_content(call,attempts=2):
    """Bound malformed reviewer output; never retry the same defect indefinitely."""
    last=None
    for n in range(attempts):
        try: return call()
        except ContentFailure as e:
            last=e
            if n+1>=attempts: raise Blocked("malformed model review output after bounded retries: "+str(e)[:500]) from e
    raise Blocked("malformed model review output: "+str(last)[:500])

def body_html_signature(out,deck):
    html=(out/"note.html").read_text(encoding="utf-8")
    count=len(deck["cards"])
    html,n=re.subn(r"<footer\b[^>]*>.*?</footer>","<footer/>",html,flags=re.S)
    if n!=count: raise ValueError("unexpected footer count")
    html,n=re.subn(r' data-platform="(?:xiaohongshu|douyin|wechat)"',' data-platform="edition"',html)
    if n!=count: raise ValueError("unexpected platform attribute count")
    return digest(html)

def check_platform_bodies(packet,ready,decks):
    for lang in ("zh-CN","en"):
        signatures={body_html_signature(ready/e["variant"],decks[e["variant"]])
                    for e in edition_packets(packet) if e["routing"]["language"]==lang}
        if len(signatures)!=1: raise ValueError(lang+": rendered HTML differs outside platform footer/attribute")

def comparison_sheet(page_map,variants,page,work):
    from PIL import Image
    # Real thumbnails, never mock images; two rows (zh-CN, en) by three platforms.
    sheet=Image.new("RGB",(540,480),"white")
    for i,v in enumerate(variants):
        with Image.open(page_map[v][page-1]) as im:
            im=im.convert("RGB")
            im.thumbnail((180,240))
            sheet.paste(im,((i%3)*180+(180-im.width)//2,(i//3)*240+(240-im.height)//2))
    target=work/"thumbs"/f"comparison-{page:02d}.png"
    target.parent.mkdir(parents=True,exist_ok=True)
    sheet.save(target)
    return target

def cached_call(pi,role,payload,work,images=()):
    cache=work/"reviews"/(role+"-"+digest({"payload":payload,"images":[sha(p) for p in images]})+".json")
    if cache.exists(): return read(cache)
    result=pi.call(role,payload,work/"logs",images)
    # Do not cache malformed reviews; validate before caller commits the checkpoint.
    return result,cache

def math_review(pi,packet,bundle,work):
    count=len(bundle["zh-CN"]["cards"])
    payload={"task":packet,"bundle":bundle}
    got=cached_call(pi,"review_math",payload,work)
    r,cache=got if isinstance(got,tuple) else (got,None)
    check_review(r,count)
    if r["verdict"]=="pass" and (r.get("checked_languages")!=["zh-CN","en"] or r.get("checked_pages")!=list(range(1,count+1))):
        raise ContentFailure("math reviewer did not attest to all pages and languages")
    if cache: atomic_json(cache,r)
    return r

def review_visual(pi,packet,deck,pages,work,variant,comparison=None):
    from PIL import Image
    results=[]
    for i,p in enumerate(pages,1):
        thumb=work/"thumbs"/variant/f"phone-{i:02d}.png"
        thumb.parent.mkdir(parents=True,exist_ok=True)
        with Image.open(p) as im:
            im.thumbnail((360,480)); im.save(thumb)
        payload={"task":packet,"edition":variant,"card":deck["cards"][i-1],"page":i,
                 "instruction":"Inspect the two attached images of this single page. Use global page index."}
        images=[p,thumb]
        if comparison is not None:
            images.append(comparison[i-1])
            payload["comparison_order"]=["zh-CN/xiaohongshu","zh-CN/douyin","zh-CN/wechat","en/xiaohongshu","en/douyin","en/wechat"]
            payload["instruction"]+=" Third image is a 3-column, 2-row contact sheet for this page. Compare all six thumbnails for shared visual system. Pass requires cross_edition_consistency=pass."
        got=cached_call(pi,"review_visual",payload,work,images)
        r,cache=got if isinstance(got,tuple) else (got,None)
        r=check_review(r,len(pages))
        if r["verdict"]=="pass" and (r.get("seen_pages")!=[i] or r.get("edition")!=variant):
            raise ContentFailure("visual reviewer missing edition/page "+variant+":"+str(i))
        if comparison is not None and r["verdict"]=="pass" and r.get("cross_edition_consistency")!="pass": raise ContentFailure("missing cross-edition visual comparison for page "+str(i))
        if any(x["page"] not in (0,i) for x in r["issues"]): raise ContentFailure("visual issue refers to another page")
        if cache: atomic_json(cache,r)
        results.append(r)
        # Fail early on defects, repair both languages before more visual calls.
        if r["verdict"]!="pass": break
    verdict="blocked" if any(r["verdict"]=="blocked" for r in results) else "needs_fix" if any(r["verdict"]=="needs_fix" for r in results) else "pass"
    return {"verdict":verdict,"issues":[x for r in results for x in r["issues"]],
            "evidence":[x for r in results for x in r["evidence"]],"pages":results}

def render_cached(deck,ep,out,c,work):
    marker=work/"renders"/(ep["variant"]+".json")
    if marker.exists() and out.exists():
        record=read(marker)
        if record.get("deck_hash")==digest(deck) and record.get("inventory")==inventory(out):
            try:
                pages=check_assets(out)
                if read(out/"content.json")==deck and read(out/"png/manifest.json")["scale"]==c["scale"]: return pages
            except (ValueError,KeyError,OSError): pass
    pages=render(deck,ep,out,c)
    atomic_json(marker,{"deck_hash":digest(deck),"inventory":inventory(out)})
    return pages

def sealed_inventory(packet,ready):
    return {e["variant"]:inventory(ready/e["variant"]) for e in edition_packets(packet)}

def execute(conn,packet,c,pi):
    stop=getattr(pi,"stop_event",None)
    check_stop(stop)
    key=packet["key"]
    assert_current(packet)
    editions=edition_packets(packet)
    for e in editions: guard_dest(e)
    work=STATE/"work"/key/packet["fingerprint"]
    work.mkdir(parents=True,exist_ok=True)
    ready=work/"ready"; seal=work/"seal.json"; cp=work/"checkpoint.json"
    runtime=work/"runtime.json"
    if runtime.exists() and read(runtime)!=pi.identity: raise Blocked("Pi image/version or registry changed; restart unpromoted bundle explicitly")
    if not runtime.exists(): atomic_json(runtime,pi.identity)
    if seal.exists():
        if sealed_inventory(packet,ready)!=read(seal): raise Blocked("sealed bundle changed")
        for e in editions: check_assets(ready/e["variant"])
        update(conn,key,"PROMOTING")
        promote_bundle(packet,ready)
        if getattr(pi,"journal",None): pi.journal.finalize(packet,read(seal))
        return "VERIFIED" if c["visual"]=="agent" else "VISUAL_SKIPPED" if c["visual"]=="skip" else "MANUAL_REVIEW"
    # Protect all six slots before generation. Only sealed promotion may resume writes.
    for e in editions:
        if any(p.name!=".gitkeep" for p in guard_dest(e).iterdir()):
            raise Blocked("existing edition "+e["variant"]+"; no overwrite of any slot")
    state=read(cp) if cp.exists() else {"round":0,"candidate":None,"feedback":None}
    epoch=state.get("repair_epoch","initial")
    if state.get("stop_reason") in {"repeated_candidate","stagnant_issues"}:
        raise Blocked("repair budget exhausted; prior convergence stop; explicit retry --repair required")
    while state["round"]<=c["repair_rounds"]:
        check_stop(stop)
        candidate=state.get("candidate")
        if candidate is None:
            update(conn,key,"REPAIRING" if state["round"] else "GENERATING")
            try:
                response=pi.call("generate",{"task":packet,"previous":state.get("previous"),
                                              "feedback":state.get("feedback"),"repair_round":state["round"]},work/"logs")
                if isinstance(response,dict) and "blocked" in response: raise Blocked(str(response["blocked"])[:2000])
                try:
                    candidate=resolve_generation(response,state.get("previous"),state.get("feedback"))
                except ValueError as e:
                    state={"repair_epoch":epoch,"round":state["round"]+1,"candidate":None,"previous":state.get("previous"),
                           "feedback":{"gate":"patch","error":str(e)[:2000],"require_full_bundle":True}}
                    atomic_json(cp,state)
                    continue
            except ContentFailure as e:
                # Length/malformed content belongs in the bounded repair loop, not infra retry.
                state={"repair_epoch":epoch,"round":state["round"]+1,"candidate":None,"previous":state.get("previous"),
                       "feedback":feedback_from_exception(e)}
                atomic_json(cp,state)
                continue
            state["candidate"]=candidate; atomic_json(cp,state)
        check_stop(stop)
        # Diagnose both languages and draft layout before independent math review.
        # No diagnostic HTML or PNG can enter ready/ or promotion.
        from .diagnostics import diagnose
        feedback=diagnose(candidate,packet,work,c)
        check_stop(stop)

        if feedback is None:
            update(conn,key,"REVIEWING")
            from .review_coverage import report as coverage_report,compare as coverage_compare
            coverage=coverage_report(packet["topic"],candidate)
            coverage["repair_delta"]=coverage_compare(packet["topic"],state.get("previous"),candidate)
            atomic_json(work/"coverage-review.json",coverage)
            math=bounded_content(lambda:math_review(pi,packet,candidate,work))
            atomic_json(work/"math-review.json",math)
            check_stop(stop)
            atomic_json(work/"math-review-identity.json",{"candidate_hash":digest(candidate),"review_hash":digest(math),"packet_fingerprint":packet["fingerprint"]})
            if math["verdict"]=="blocked": raise Blocked("bilingual math reviewer blocked; see review JSON")
            if math["verdict"]=="needs_fix": feedback={"gate":"math","review":math}

        # A rejected or blocked math candidate must never enter the six-edition renderer.
        if feedback is None:
            update(conn,key,"RENDERING")
            active="bilingual"
            try:
                decks=derive(candidate,packet)
                page_map={}
                for e in editions:
                    check_stop(stop)
                    active=e["variant"]
                    page_map[active]=render_cached(decks[active],e,ready/active,c,work)
                active="cross-platform HTML"
                check_platform_bodies(packet,ready,decks)
            except (ValueError,KeyError,TypeError) as e:
                feedback=feedback_from_exception(e,active)
            except Exception as e:
                import jsonschema
                if isinstance(e,jsonschema.ValidationError): feedback=feedback_from_exception(e,active)
                else: raise
            else:
                update(conn,key,"REVIEWING")
                visuals={}
                feedback=None
                ordered=[next(e["variant"] for e in editions if e["routing"]["language"]==l and e["routing"]["platform"]==p) for l in ("zh-CN","en") for p in ("xiaohongshu","douyin","wechat")]
                comparison=[comparison_sheet(page_map,ordered,i,work) for i in range(1,len(candidate["zh-CN"]["cards"])+1)] if c["visual"]=="agent" else None
                for e in editions:
                    v=e["variant"]
                    visual=(bounded_content(lambda:review_visual(pi,packet,decks[v],page_map[v],work,v,comparison if v==ordered[0] else None))
                            if c["visual"]=="agent" else {"verdict":"pending","issues":[],"evidence":["NOT_RUN: visual review explicitly skipped for production" if c["visual"]=="skip" else "NOT_RUN: human visual review required"]})
                    visuals[v]=visual
                    atomic_json(work/"visual-reviews.json",visuals)
                    if visual["verdict"]=="blocked": raise Blocked("visual reviewer blocked "+v)
                    if visual["verdict"]=="needs_fix":
                        feedback={"gate":"visual","edition":v,"review":visual}; break
                if feedback is None:
                    check_stop(stop)
                    assert_current(packet)
                    version=re.search(r"version:\s*['\"]?([0-9.]+)",(SKILL/"SKILL.md").read_text(encoding="utf-8"))
                    if not version: raise Blocked("Skill version missing")
                    import jsonschema
                    schema=jsonschema.Draft202012Validator(read(ROOT/"schemas/publication.schema.json"))
                    for e in editions:
                        v=e["variant"]; out=ready/v; q=e["routing"]
                        (out/"review.md").write_text(
                            "# Automated bilingual bundle review (human approval NOT_RUN)\n\n"
                            +"Topic: "+packet["topic_id"]+"\n\nEdition: "+v+"\n\nFingerprint: "+packet["fingerprint"]
                            +"\n\nBilingual bundle hash: "+digest(candidate)
                            +"\n\n## Independent math agent (both languages)\n\n"+json.dumps(math,ensure_ascii=False,indent=2)
                            +"\n\n## Visual review (this edition)\n\n"+json.dumps(visuals[v],ensure_ascii=False,indent=2)
                            +"\n\n## Cross-edition comparison (first edition reviewer)\n\n"+json.dumps(visuals[ordered[0]],ensure_ascii=False,indent=2)
                            +"\n\n## Limits\n\nAgent review is not human proof or platform testing. Publication review fields remain pending until an editor confirms them.\n",
                            encoding="utf-8")
                        pub={"schema_version":1,"topic_id":packet["topic_id"],"variant":v,"title":decks[v]["title"],
                             "platform":q["platform"],"language":q["language"],"status":"reviewing","skill_version":version.group(1),
                             "review":{"math":"pending","visual":"pending","evidence":"review.md"}}
                        schema.validate(pub); atomic_json(out/"publication.json",pub)
                        check_assets(out)
                    # One seal for all six editions; no slot is promoted before it exists.
                    atomic_json(seal,sealed_inventory(packet,ready))
                    update(conn,key,"PROMOTING")
                    promote_bundle(packet,ready)
                    if getattr(pi,"journal",None): pi.journal.finalize(packet,read(seal))
                    return "VERIFIED" if c["visual"]=="agent" else "VISUAL_SKIPPED" if c["visual"]=="skip" else "MANUAL_REVIEW"
        from .convergence import record_failure
        summary=record_failure(work,candidate,feedback,state["round"],epoch)
        reason="repeated_candidate" if summary["repeated_candidate"] else "stagnant_issues" if summary["stagnant_issues"] else None
        if reason:
            # Preserve actual repair count and a typed reason, while keeping
            # compatibility with the explicit retry --repair recovery contract.
            feedback={**feedback,"convergence":summary,"reason":reason}
            state={"repair_epoch":epoch,"round":state["round"]+1,"candidate":None,"previous":candidate,"feedback":feedback,"stop_reason":reason}
            atomic_json(cp,state)
            raise Blocked("repair budget exhausted; convergence stopped "+reason+"; inspect best-candidate.json")
        state={"repair_epoch":epoch,"round":state["round"]+1,"candidate":None,"previous":candidate,"feedback":{**feedback,"convergence":summary}}
        atomic_json(cp,state)
    raise Blocked("repair budget exhausted; see checkpoint and logs")
