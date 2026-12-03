"""One bilingual teaching plan, deterministically materialized into six editions."""
from copy import deepcopy
import re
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
    if structural(bundle["zh-CN"])!=structural(bundle["en"]):
        raise ValueError("bilingual layout/theme/sequence/figure/math/numeric-token/field structure mismatch; revise both decks together")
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
