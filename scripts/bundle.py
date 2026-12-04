"""One bilingual teaching plan, deterministically materialized into six editions."""
from copy import deepcopy
import json, re
import unicodedata
import xml.etree.ElementTree as ET
from .core import SKILL, read, edition_packets

LANGUAGES=("zh-CN","en")
TEXT_FIELDS={"title","series","goal","curriculum","source","eyebrow","lead","caption","takeaway","cue","text"}
MATH_FIELDS={"formula","math"}

def numeric_tokens(text, *, unit_compounds=True):
    # Normalize typography, but keep every meaningful numeric sign/operator as
    # a separate token. 3+2 and 3 + 2 are identical; -2 and 2 are not.
    text=unicodedata.normalize("NFKC",text).replace("−","-")
    text=re.sub(r"(?<=\d)\s*[–—]\s*(?=\d)","-",text)
    # Hyphens in known numeric compound unit adjectives are punctuation, not
    # subtraction. Unknown symbolic expressions such as 5-x remain strict.
    if unit_compounds:
        text=re.sub(r"(?<=\d)-(?=(?:minute|second|hour|day|week|month|year|metre|meter|centimetre|centimeter|kilometre|kilometer|gram|kilogram|litre|liter)s?\b)"," ",text,flags=re.I)
    # Ignore prose hyphens (e.g. one-to-one); retain signs adjoining numbers
    # even with spacing. Mathematical expressions in MathML remain exact.
    return tuple(re.findall(r"\d+(?:\.\d+)?|[≤≥≠=<>±%×÷]|[+-](?=\s*\d)|(?<=\d)[+-]",text))

def math_signature(s):
    if not isinstance(s,str) or "<!" in s or "<?" in s: raise ValueError("invalid MathML")
    try: root=ET.fromstring(s)
    except ET.ParseError as e: raise ValueError("invalid MathML: "+str(e)) from e
    def walk(e):
        text=" ".join((e.text or "").split())
        # Only prose inside mtext may be localized; preserve explicit numeric tokens.
        if e.tag=="mtext": text=numeric_tokens(text,unit_compounds=False)
        return (e.tag,tuple(sorted(e.attrib.items())),text," ".join((e.tail or "").split()),tuple(walk(x) for x in e))
    return walk(root)

def prose_signature(text):
    """Role-aware, narrowly recognized comparison; all other prose stays ordered."""
    normalized=unicodedata.normalize("NFKC",text).strip()
    zh=re.fullmatch(r"(\d+(?:\.\d+)?)\s*是\s*(\d+(?:\.\d+)?)\s*的\s*(\d+(?:\.\d+)?)\s*倍[。.!]?",normalized)
    en=re.fullmatch(r"(\d+(?:\.\d+)?)\s+is\s+(\d+(?:\.\d+)?)\s+times\s+as\s+(?:many|much)\s+as\s+(\d+(?:\.\d+)?)[.!]?",normalized,re.I)
    if zh:return ("multiplicative_comparison",zh[1],zh[2],zh[3])
    if en:return ("multiplicative_comparison",en[1],en[3],en[2])
    return numeric_tokens(text)

def structural(value, field=""):
    if field in MATH_FIELDS: return math_signature(value)
    if field in TEXT_FIELDS:
        if not isinstance(value,str): raise ValueError("localized text must be string")
        return ("localized",prose_signature(value))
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

# Deliberately smaller than RFC 6902: no deletion, array mutation, arbitrary
# keys, routing changes, or math/figure replacement. Full bundles remain valid.
PATCH_GATES={"schema","communication","render","render_or_consistency","math","visual"}
PATCH_PATH=re.compile(r"/(zh-CN|en)(?:/cards/(0|[1-9][0-9]*)(?:/blocks/(0|[1-9][0-9]*))?)?/([a-z_]+)")
ROOT_PATCH_FIELDS={"title","series","goal","curriculum","source"}
CARD_PATCH_FIELDS={"title","eyebrow","lead","caption","takeaway","cue"}
BLOCK_PATCH_FIELDS={"title","text"}


def resolve_generation(response, previous=None, feedback=None):
    """Materialize a full candidate without mutating the previous bundle.

    Validation and math review of the complete candidate remain mandatory.
    """
    if not isinstance(response,dict):
        raise ValueError("generator response must be an object")
    if "semantic_patch" in response:
        from .semantic_patch import apply
        return apply(response,previous,feedback)
    if "patch" not in response:
        return response
    if (set(response)!={"patch"} or not isinstance(previous,dict)
            or set(previous)!=set(LANGUAGES) or not isinstance(feedback,dict)
            or feedback.get("gate") not in PATCH_GATES or feedback.get("require_full_bundle")):
        raise ValueError("patch not permitted; return a complete bilingual bundle")
    ops=response["patch"]
    if not isinstance(ops,list) or not 1<=len(ops)<=24:
        raise ValueError("patch must have 1–24 operations")
    candidate=deepcopy(previous)
    seen=set()
    for op in ops:
        if (not isinstance(op,dict) or set(op)!={"op","path","value"}
                or op["op"] not in ("add","replace") or not isinstance(op["path"],str)
                or len(op["path"])>128 or not isinstance(op["value"],str)
                or not op["value"].strip() or len(op["value"])>2000):
            raise ValueError("invalid text patch operation")
        path=op["path"]
        match=PATCH_PATH.fullmatch(path)
        if not match or path in seen:
            raise ValueError("unsupported or duplicate patch path: "+path)
        seen.add(path)
        language,card_index,block_index,field=match.groups()
        allowed=ROOT_PATCH_FIELDS if card_index is None else BLOCK_PATCH_FIELDS if block_index is not None else CARD_PATCH_FIELDS
        if field not in allowed:
            raise ValueError("patch cannot change protected field: "+path)
        try:
            parent=candidate[language]
            if card_index is not None: parent=parent["cards"][int(card_index)]
            if block_index is not None: parent=parent["blocks"][int(block_index)]
        except (KeyError,IndexError,TypeError,ValueError) as e:
            raise ValueError("patch parent does not exist: "+path) from e
        if not isinstance(parent,dict):
            raise ValueError("patch parent must be an object: "+path)
        exists=field in parent
        if (op["op"]=="add" and exists) or (op["op"]=="replace" and (not exists or not isinstance(parent[field],str))):
            raise ValueError("patch add requires absent field; replace requires existing text: "+path)
        parent[field]=op["value"]
    if candidate==previous:
        raise ValueError("patch did not change the candidate")
    return candidate
