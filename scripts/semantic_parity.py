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
    units=[((m[1],),UNITS[m[2]]) for m in UNIT_RE.finditer(text)
           if not re.match(r"\s*(?:/|\^|\*|·|每|per\b)",text[m.end():],re.I)]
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


# V2 runs report-only until a corpus differential review supports enabling it.
# Parse recognized standalone measurements with explicit source spans. Never
# infer that an unrecognized expression is equivalent or incorrect.
_UNIT_ALIASES={
    **{k:(v,1) for k,v in UNITS.items()},
    "平方米":("m",2),"平方分米":("dm",2),"平方厘米":("cm",2),"平方毫米":("mm",2),"平方千米":("km",2),
    "立方米":("m",3),"立方分米":("dm",3),"立方厘米":("cm",3),"立方毫米":("mm",3),
    "秒":("s",1),"分钟":("min",1),"小时":("h",1),"seconds":("s",1),"second":("s",1),
    "minutes":("min",1),"minute":("min",1),"hours":("h",1),"hour":("h",1),
    "克":("g",1),"千克":("kg",1),"公斤":("kg",1),"g":("g",1),"kg":("kg",1),
    "升":("L",1),"毫升":("mL",1),"L":("L",1),"mL":("mL",1),
}
for _unit in ("mm","cm","dm","m","km"):
    for _power in (2,3):
        _UNIT_ALIASES[_unit+"^"+str(_power)]=(_unit,_power)
        _UNIT_ALIASES[_unit+str(_power)]=(_unit,_power)
_ALT="|".join(re.escape(x) for x in sorted(_UNIT_ALIASES,key=len,reverse=True))
_MEASURE=re.compile(CN_NUM+r"\s*("+_ALT+r")(?![\w^/])",re.ASCII)
# ASCII word boundaries allow Chinese prose directly after a unit. English
# words, exponents, ratios and products cannot be partially matched.
_DIMENSION={"mm":"length","cm":"length","dm":"length","m":"length","km":"length",
            "s":"time","min":"time","h":"time","g":"mass","kg":"mass","L":"volume","mL":"volume"}
def measurement_claims(text):
    from decimal import Decimal
    normalized=_normalize(text)
    found=[]
    for m in _MEASURE.finditer(normalized):
        # A slash or explicit multiplication in an adjacent compound unit is
        # not yet supported. Avoid splitting fractions and scientific notation.
        before=normalized[:m.start()]
        after=normalized[m.end():]
        if re.search(r"(?:[/\w.]$|/\s+$)",before,re.ASCII) or re.match(r"\s*(?:/|\^|\*|·|每|per\b|[²³])",after,re.I):
            continue
        unit,power=_UNIT_ALIASES[m[2]]
        dimension={2:"area",3:"volume"}.get(power,_DIMENSION[unit])
        found.append({"claim_type":"measurement","value":str(Decimal(m[1]).normalize()),
                      "unit":unit,"power":power,"dimension":dimension,"span":[m.start(),m.end()]})
    return found

def measurement_advisories(bundle):
    """Explicit paired measurement differences, not a blocking proof.

    Different numerical values may describe a legitimate conversion and are
    not compared here. No raw source prose is copied into diagnostics.
    """
    issues=[]
    def walk(a,b,path):
        if isinstance(a,dict) and isinstance(b,dict):
            for k in sorted(a.keys()&b.keys()):
                if k not in {"source","language","platform"}:walk(a[k],b[k],path+[k])
        elif isinstance(a,list) and isinstance(b,list) and len(a)==len(b):
            for i,(x,y) in enumerate(zip(a,b)):walk(x,y,path+[i])
        elif isinstance(a,str) and isinstance(b,str) and path and path[-1] in {"title","goal","lead","caption","takeaway","cue","text","eyebrow"}:
            left,right=measurement_claims(a),measurement_claims(b)
            if not left or len(left)!=len(right) or [x["value"] for x in left]!=[x["value"] for x in right]:return
            for i,(x,y) in enumerate(zip(left,right)):
                if (x["unit"],x["power"])!=(y["unit"],y["power"]):
                    issues.append({"code":"SEMANTIC_MEASUREMENT_V2","path":path,"claim_index":i,
                                   "zh":x,"en":y,"status":"REVIEW_REQUIRED","blocking":False})
    walk(bundle["zh-CN"],bundle["en"],[])
    return issues


# Explicit, isolated solution-count assertions. Broader natural-language
# quantification requires scope resolution and remains for independent review.
_SOLUTION_COUNT={
    "zh-CN":{"无解":"zero","没有解":"zero","恰有一个解":"one","有且仅有一个解":"one","有唯一解":"one","有无穷多个解":"infinite","有无限多个解":"infinite"},
    "en":{"no solution":"zero","has no solution":"zero","exactly one solution":"one","has exactly one solution":"one","a unique solution":"one","has a unique solution":"one","infinitely many solutions":"infinite","has infinitely many solutions":"infinite"},
}
def _solution_count(text,lang):
    # Only whole clauses/fields. Avoid hypothetical or negated statements,
    # questions and compound claims whose quantifier scopes are ambiguous.
    s=_normalize(text).strip().rstrip("。.!").strip().casefold()
    return _SOLUTION_COUNT[lang].get(s)

def claim_advisories(bundle):
    issues=[]
    def walk(a,b,path):
        if isinstance(a,dict) and isinstance(b,dict):
            for k in sorted(a.keys()|b.keys()):
                if k=="symbolic_claim":
                    x,y=a.get(k),b.get(k)
                    if x!=y:
                        fields=sorted({field for field in set(x or {})|set(y or {}) if (x or {}).get(field)!=(y or {}).get(field)}) if all(v is None or isinstance(v,dict) for v in (x,y)) else ["invalid_type"]
                        issues.append({"code":"SEMANTIC_SYMBOLIC_DECLARATION","path":path+[k],"differing_fields":fields,"blocking":False,"status":"REVIEW_REQUIRED"})
                elif k in a and k in b and k not in {"source","language","platform"}:walk(a[k],b[k],path+[k])
        elif isinstance(a,list) and isinstance(b,list) and len(a)==len(b):
            for i,(x,y) in enumerate(zip(a,b)):walk(x,y,path+[i])
        elif isinstance(a,str) and isinstance(b,str) and path and path[-1] in {"title","lead","takeaway","text","caption"}:
            x,y=_solution_count(a,"zh-CN"),_solution_count(b,"en")
            if x and y and x!=y:
                issues.append({"code":"SEMANTIC_SOLUTION_COUNT","path":path,"zh":x,"en":y,"blocking":False,"status":"REVIEW_REQUIRED"})
    walk(bundle["zh-CN"],bundle["en"],[])
    return issues
