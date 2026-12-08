"""Conservative bilingual claim-conflict detector, not a translation or proof engine.

Only compare corresponding fields with explicitly recognized, unambiguous claims
in both languages. Unknown grammar stays for independent math review.
"""
import re
import unicodedata
import xml.etree.ElementTree as ET

NUM=r"(?<![\w.])([+-]?\d+(?:\.\d+)?)(?![\d.])"
# A lookbehind on digits rather than word characters accommodates Chinese text.
CN_NUM=r"(?<![\d.])([+-]?\d+(?:\.\d+)?)(?![\d.])"
REL_ZH={"大于":">","小于":"<","不大于":"<=","不小于":">=","等于":"="}
REL_EN={"greater than":">","less than":"<","no greater than":"<=","no less than":">=","equal to":"="}
PATTERNS={
    "zh-CN": (
        ("comparison",re.compile(CN_NUM+r"\s*(不大于|不小于|大于|小于|等于)\s*"+CN_NUM),REL_ZH,False),
        ("percent_change",re.compile(r"(增加|减少|增长|下降)\s*"+CN_NUM+r"\s*%"),{"增加":"+","增长":"+","减少":"-","下降":"-"},True),
        ("bound",re.compile(r"(至少|至多|最多)\s*"+CN_NUM),{"至少":">=","至多":"<=","最多":"<="},True),
    ),
    "en": (
        ("comparison",re.compile(NUM+r"\s+is\s+(no greater than|no less than|greater than|less than|equal to)\s+"+NUM,re.I),REL_EN,False),
        ("percent_change",re.compile(r"\b(increase|decrease|increased|decreased)\s+by\s+"+NUM+r"\s*%",re.I),{"increase":"+","increased":"+","decrease":"-","decreased":"-"},True),
        ("bound",re.compile(r"\b(at least|at most)\s+"+NUM,re.I),{"at least":">=","at most":"<="},True),
    )
}
UNITS={"mm":"mm","cm":"cm","dm":"dm","m":"m","km":"km","毫米":"mm","厘米":"cm","分米":"dm","米":"m","千米":"km"}
# Require explicit adjacent number and recognized length unit, not a prefix of
# a word or a squared/cubed unit. Areas and compound units remain out of scope.
UNIT_RE=re.compile(CN_NUM+r"\s*(千米|分米|厘米|毫米|米|mm|cm|dm|km|m)(?![A-Za-z0-9²³^/])")

def _normalize(text):
    # Keep superscript unit powers visible for exclusion before normalizing.
    return unicodedata.normalize("NFKC",text.replace("²","^2").replace("³","^3")).replace("−","-")

def claims(text, lang):
    text=_normalize(text)
    result={}
    for kind, pattern, operators, unary in PATTERNS[lang]:
        entries=[]
        for m in pattern.finditer(text):
            # Avoid interpreting an explicitly negated predicate as affirmative.
            if unary:
                op,num=m.groups()
                if re.search(r"(?:not|never|不要|并非|不是|不)\s*$",text[:m.start()],re.I):
                    continue
                entries.append(((num,),operators[op.lower()]))
            else:
                left,op,right=m.groups()
                if re.search(r"(?:not|never|并非|不是)\s*$",text[:m.start()],re.I):
                    continue
                entries.append(((left,right),operators[op.lower()]))
        if entries:
            result[kind]=entries
    units=[((m[1],),UNITS[m[2]]) for m in UNIT_RE.finditer(text)]
    if units:
        result["length_unit"]=units
    return result

def conflicts(bundle):
    """Return only explicit paired contradictions; unsupported cases are not PASS proof."""
    issues=[]
    def compare(a,b,path):
        if isinstance(a,dict) and isinstance(b,dict):
            for k in sorted(a.keys()&b.keys()):
                if k in {"language","platform","source"}:
                    continue
                compare(a[k],b[k],path+[k])
        elif isinstance(a,list) and isinstance(b,list) and len(a)==len(b):
            for i,(x,y) in enumerate(zip(a,b)):
                compare(x,y,path+[i])
        elif isinstance(a,str) and isinstance(b,str):
            if path and path[-1] in {"formula","math"}:
                try:
                    # Standalone unit tokens in mtext are frequently localized.
                    def units(x):
                        return [UNITS.get((n.text or "").strip()) for n in ET.fromstring(x).iter("mtext")]
                    u,v=units(a),units(b)
                    if len(u)==len(v) and any(x and y and x!=y for x,y in zip(u,v)):
                        issues.append({"code":"SEMANTIC_MATHML_UNIT","path":path,"message":"Explicit MathML length units differ."})
                except ET.ParseError:
                    pass
                return
            if not path or path[-1] not in {"title","goal","lead","caption","takeaway","cue","text","eyebrow"}:
                return
            aa,bb=claims(a,"zh-CN"),claims(b,"en")
            for kind in sorted(aa.keys()&bb.keys()):
                u,v=aa[kind],bb[kind]
                if len(u)==len(v) and [x[0] for x in u]==[x[0] for x in v] and u!=v:
                    issues.append({"code":"SEMANTIC_"+kind.upper(),"path":path,"message":"Explicit bilingual "+kind+" differs."})
    compare(bundle["zh-CN"],bundle["en"],[])
    return issues
