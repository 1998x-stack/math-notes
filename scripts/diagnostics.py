"""Aggregate independent deterministic checks by candidate hash; never release drafts."""
import json,sys
from .core import SKILL,HERE,atomic_json,digest,read
from .bundle import validate_bundle

def diagnose(bundle,packet,work,c):
    import jsonschema
    import xml.etree.ElementTree as ET
    from .workflow import run_tool,RenderFailure,feedback_from_exception
    schema=jsonschema.Draft202012Validator(read(SKILL/"assets/content.schema.json"))
    issues=[];checks=[];advisories=[]
    candidate_hash=digest(bundle)
    folder=work/"diagnostics"/candidate_hash
    def issue(gate,language,message,**details):
        issues.append({"gate":gate,"edition":language,"severity":"P1","message":str(message)[:2000],**details})
    def check(gate,language,status,**details):
        checks.append({"gate":gate,"edition":language,"status":status,**details})
    valid={}
    for lang in ("zh-CN","en"):
        deck=bundle.get(lang) if isinstance(bundle,dict) else None
        errors=list(schema.iter_errors(deck))
        for e in errors:issue("schema",lang,e.message,path=list(e.absolute_path),validator=e.validator,code="SCHEMA_"+str(e.validator))
        valid[lang]=not errors
        check("schema",lang,"PASS" if valid[lang] else "FAIL")
    if all(valid.values()):
        try:validate_bundle(bundle,packet)
        except (ValueError,KeyError,TypeError,jsonschema.ValidationError) as e:
            issue("render_or_consistency","bilingual",e);check("parity","bilingual","FAIL")
        else:
            from .semantic_parity import conflicts,measurement_advisories,claim_advisories
            advisories.extend(measurement_advisories(bundle))
            advisories.extend(claim_advisories(bundle))
            found=conflicts(bundle)
            for item in found:issue("render_or_consistency","bilingual",item["message"],code=item["code"],path=item["path"])
            check("parity","bilingual","FAIL" if found else "PASS",semantic_scope="explicit supported paired claims only")
    else:check("parity","bilingual","NOT_RUN",reason="schema dependency")
    for lang in ("zh-CN","en"):
        if not valid[lang]:
            for gate in ("communication","layout"):check(gate,lang,"NOT_RUN",reason="schema dependency")
            continue
        deck=bundle[lang];source=folder/(lang+".json");atomic_json(source,deck)
        try:
            result=json.loads(run_tool([sys.executable,str(SKILL/"scripts/communication.py"),str(source)],c["render_timeout"]))
            check("communication",lang,result["status"])
            # The Skill explicitly skips the communication proxy in editorial mode.
            allowed_skip=result["status"]=="SKIP" and deck.get("mode","editorial")=="editorial" and result.get("mode")=="editorial" and not result.get("errors")
            if result["status"]!="PASS" and not allowed_skip:
                errors=result.get("errors") or []
                if errors:
                    for message in errors:issue("communication",lang,message)
                else:issue("communication",lang,"communication returned non-PASS without evidence",code="COMMUNICATION_NON_PASS")
        except RenderFailure as e:
            detail=feedback_from_exception(e,lang)
            errors=(e.details or {}).get("errors") or [str(e)]
            for message in errors:issue("communication",lang,message)
            check("communication",lang,"FAIL",details=detail)
        if not c.get("diagnostic_browser",True):
            check("layout",lang,"NOT_RUN",reason="diagnostic browser explicitly disabled")
            continue
        try:
            result=json.loads(run_tool([sys.executable,str(HERE/"diagnostic_browser.py"),str(source),"--skill",str(SKILL)],c["render_timeout"]))
        except RenderFailure as e:
            # A tool failure with no draft evidence is not a content verdict.
            from .core import InfraFailure
            raise InfraFailure("diagnostic browser failed: "+str(e)[:500]) from e
        atomic_json(folder/(lang+"-layout.json"),result)
        check("layout",lang,result["status"],evidence=str(folder/(lang+"-layout.json")))
        for message in result.get("errors",[]):issue("layout",lang,message)
        for page in result["pages"]:
            for message in page["errors"]:
                typed=[x for x in result.get("typed_issues",[]) if x.get("page")==page["page"] and x.get("message")==message and x.get("code") in {"LAYOUT_HORIZONTAL_OVERFLOW","LAYOUT_CLIPPED_VERTICAL_OVERFLOW"}]
                if typed:
                    for x in typed:issue("layout",lang,message,**{k:x[k] for k in ("page","code","element","metric","measured","allowed","excess_px")})
                else:issue("layout",lang,message,page=page["page"])
        if result["status"]!="PASS" and not result.get("errors") and not any(x["errors"] for x in result["pages"]):
            issue("layout",lang,"draft layout returned non-PASS without evidence")
    report={"candidate_hash":candidate_hash,"checks":checks,"issues":issues,"advisories":advisories}
    atomic_json(folder/"report.json",report)
    if not issues:return None
    # Legacy gate/path contract remains available to the existing text repair.
    first=issues[0]
    return {"gate":first["gate"] if first["gate"]!="layout" else "render",
            "edition":first["edition"],"error":first["message"],
            "diagnostics":report}
