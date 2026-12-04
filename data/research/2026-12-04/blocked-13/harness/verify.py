"""Offline gate replay for proposed blocked-13 fixes.

Gates replayed: jsonschema (content.schema.json), bilingual structural/figure/math/numeric-token
parity (scripts/bundle.py validate_bundle), communication preflight under Python 3.12
(weighted-char budgets), and the browser layout audit via build.py + export.py under the
interpreter that has playwright.
"""
import copy, json, subprocess, sys, os
ROOT="/Users/x/Desktop/codes/math-notes"
SKILL=ROOT+"/.pi/skills/math-note-design"
sys.path.insert(0,ROOT)
PY312="/Users/x/Desktop/codes/math-notes/scripts/.venv/bin/python"
PY_PW="/Users/x/Desktop/codes/math-notes/scripts/.venv/bin/python"

def load_bundle(key):
    import glob
    d=sorted(glob.glob(f"{ROOT}/scripts/state/bundle-v2/work/{key}/*/"))[-1]
    cp=json.load(open(d+"checkpoint.json"))
    return cp["previous"]

def apply(bundle, ops):
    b=copy.deepcopy(bundle)
    for path, value in ops:
        # path: /lang/cards/N[/blocks/M]/field
        parts=[p for p in path.split("/") if p]
        cur=b
        for p in parts[:-1]:
            cur = cur[int(p)] if isinstance(cur,list) else cur[p]
        last=parts[-1]
        if isinstance(cur,list): cur[int(last)]=value
        else:
            if value is None: cur.pop(last,None)
            else: cur[last]=value
    return b

def schema(bundle):
    import jsonschema
    v=jsonschema.Draft202012Validator(json.load(open(SKILL+"/assets/content.schema.json")))
    errs=[]
    for lang in ("zh-CN","en"):
        for e in v.iter_errors(bundle[lang]):
            errs.append(f"{lang}: {list(e.absolute_path)} {e.message}")
    return errs

def parity(bundle):
    from scripts import bundle as B
    class P: routing={"stage":"primary","mode":"student-feed","content_type":"notes","theme":bundle["zh-CN"]["theme"]}
    try:
        B.validate_bundle(bundle,{"routing":P.routing})
        return []
    except ValueError as e:
        return [str(e)]

def comm(bundle):
    out=[]
    for lang in ("zh-CN","en"):
        p=f"/tmp/b13/harness/{lang}.json"
        json.dump(bundle[lang],open(p,"w"),ensure_ascii=False)
        r=subprocess.run([PY312,SKILL+"/scripts/communication.py",p],capture_output=True,text=True)
        try: res=json.loads(r.stdout)
        except Exception: out.append(f"{lang}: comm replay error {r.stderr[-300:]}"); continue
        out.append(f"{lang}: {res['status']} errors={res['errors']} warnings={res['warnings']} "+
                   "pages="+str([(pg['page'],pg['weighted_chars'],pg['budget']) for pg in res['pages']]))
    return out

def render(bundle, lang, tag):
    out=f"/tmp/b13/harness/{tag}"
    os.makedirs(out,exist_ok=True)
    deck=copy.deepcopy(bundle[lang]); deck["platform"]="xiaohongshu"
    json.dump(deck,open(out+"/content.json","w"),ensure_ascii=False)
    r=subprocess.run([PY_PW,SKILL+"/scripts/build.py",out+"/content.json","--out",out+"/note.html"],capture_output=True,text=True)
    if r.returncode: return [f"build FAILED: {(r.stdout+r.stderr)[-800:]}"]
    r=subprocess.run([PY_PW,SKILL+"/scripts/export.py",out+"/note.html","--out",out+"/png","--scale","1"],capture_output=True,text=True)
    try: m=json.load(open(out+"/png/manifest.json"))
    except Exception: return [f"export produced no manifest: {(r.stdout+r.stderr)[-800:]}"]
    lines=[f"manifest {m['status']} (browser {m.get('browser_version')})"]
    for p in m["pages"]:
        lines.append(f"  p{p['page']} {p['layout']} headlinePx180={p.get('headlinePx180')} maxGap={p.get('maxGap')} errors={p.get('errors')} warnings={p.get('warnings')}")
    return lines
