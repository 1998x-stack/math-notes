"""One bilingual teaching plan, deterministically materialized into six editions."""
from copy import deepcopy
import json, re
import unicodedata
import xml.etree.ElementTree as ET
from .core import SKILL, read, edition_packets

LANGUAGES=("zh-CN","en")
TEXT_FIELDS={"title","series","goal","curriculum","source","eyebrow","lead","caption","takeaway","cue","text"}
MATH_FIELDS={"formula","math"}

def numeric_tokens(text):
    # NFKC handles full-width digits/signs; preserve minus/plus and relation operators.
    text=unicodedata.normalize("NFKC",text).replace("−","-")
    return tuple(re.findall(r"[+-]?\d+(?:\.\d+)?|[≤≥≠=<>±%]",text))

def math_signature(s):
    if not isinstance(s,str) or "<!" in s or "<?" in s: raise ValueError("invalid MathML")
    try: root=ET.fromstring(s)
    except ET.ParseError as e: raise ValueError("invalid MathML: "+str(e)) from e
    def walk(e):
        text=" ".join((e.text or "").split())
        # Only prose inside mtext may be localized; preserve explicit numeric tokens.
        if e.tag=="mtext": text=numeric_tokens(text)
        return (e.tag,tuple(sorted(e.attrib.items())),text," ".join((e.tail or "").split()),tuple(walk(x) for x in e))
    return walk(root)

def structural(value, field=""):
    if field in MATH_FIELDS: return math_signature(value)
    if field in TEXT_FIELDS:
        if not isinstance(value,str): raise ValueError("localized text must be string")
        return ("localized",numeric_tokens(value))
    if isinstance(value,dict): return {k:structural(v,k) for k,v in value.items() if k not in ("language","platform")}
    if isinstance(value,list): return [structural(x) for x in value]
    return value

def _pointer(path,key):
    if isinstance(key,int): return path+"/"+str(key)
    return path+"/"+str(key).replace("~","~0").replace("/","~1")

def _jsonable(value):
    if isinstance(value,tuple): return [_jsonable(x) for x in value]
    if isinstance(value,dict): return {str(k):_jsonable(v) for k,v in value.items()}
    if isinstance(value,list): return [_jsonable(x) for x in value]
    return value

def _localized(value):
    return isinstance(value,tuple) and len(value)==2 and value[0]=="localized"

def mismatch_diagnostics(expected,actual,limit=8):
    """Bounded JSON-Pointer diagnostics with expected/actual values or token lists."""
    out=[]; truncated=[False]
    def add(path,a,b):
        if len(out)>=limit: truncated[0]=True; return
        out.append({"path":path or "/","expected":_jsonable(a),"actual":_jsonable(b)})
    def walk(a,b,path):
        if len(out)>=limit: truncated[0]=True; return
        if _localized(a) and _localized(b):
            if a[1]!=b[1]: add(path,list(a[1]),list(b[1]))
            return
        if type(a) is not type(b):
            add(path,a,b); return
        if isinstance(a,dict):
            for key in sorted(set(a)|set(b),key=str):
                child=_pointer(path,key)
                if key not in a: add(child,"<missing>",b[key])
                elif key not in b: add(child,a[key],"<missing>")
                else: walk(a[key],b[key],child)
            return
        if isinstance(a,(list,tuple)):
            if len(a)!=len(b):
                add(_pointer(path,"length"),len(a),len(b))
            for i,(x,y) in enumerate(zip(a,b)):
                walk(x,y,_pointer(path,i))
            return
        if a!=b: add(path,a,b)
    walk(expected,actual,"")
    return {"mismatches":out,"truncated":truncated[0],"limit":limit}

def validate_bundle(bundle,packet):
    import jsonschema
    if not isinstance(bundle,dict) or set(bundle)!=set(LANGUAGES):
        raise ValueError("expected exactly zh-CN and en decks in one response")
    schema=jsonschema.Draft202012Validator(read(SKILL/"assets/content.schema.json"))
    for l in LANGUAGES:
        d=bundle[l]
        schema.validate(d)
        if "footer" in d: raise ValueError("legacy custom footer forbidden; use Skill profiles")
        for k,v in {**packet["routing"],"language":l,"platform":"xiaohongshu"}.items():
            if d.get(k)!=v: raise ValueError(l+": explicit routing mismatch: "+k)
        if not d.get("theme"): raise ValueError(l+": explicit shared theme required")
    expected=structural(bundle["zh-CN"]); actual=structural(bundle["en"])
    if expected!=actual:
        diagnostics=mismatch_diagnostics(expected,actual)
        raise ValueError("bilingual layout/theme/sequence/figure/math/numeric-token/field structure mismatch; "
                         +json.dumps(diagnostics,ensure_ascii=False,separators=(",",":")))
    return bundle

def derive(bundle,packet):
    validate_bundle(bundle,packet)
    result={}
    for e in edition_packets(packet):
        q=e["routing"]
        deck=deepcopy(bundle[q["language"]])
        deck["platform"]=q["platform"]
        result[e["variant"]]=deck
    return result
