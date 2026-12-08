#!/usr/bin/env python3
"""Scoped recovery of two historically blocked geometry topics.
No Pi model claim or local queue modification; only empty edition slots are eligible.
"""
import argparse,copy,hashlib,json,shutil,subprocess,sys,tempfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
SKILL=ROOT/".pi/skills/math-note-design"
sys.path.insert(0,str(ROOT))
from scripts.bundle import structural,mismatch_diagnostics
from scripts.semantic_parity import conflicts,measurement_advisories,claim_advisories
from scripts.workflow import check_assets,body_html_signature
import jsonschema
DATA=json.loads((ROOT/"tools/blocked-geometry-decks.json").read_text(encoding="utf-8"))
LANGS=("zh-CN","en")
PLATFORMS=("xiaohongshu","douyin","wechat")
def load(p):return json.loads(p.read_text(encoding="utf-8"))
def dump(p,d):p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def run(*a):subprocess.run([str(x) for x in a],cwd=ROOT,check=True)
def process(topic,apply):
    candidates=list((ROOT/"notes/primary").glob("g*/"+"*/"+topic))
    if len(candidates)!=1:raise ValueError("Expected one topic directory")
    root=candidates[0]
    from tools.catalog import load as catalog_load
    catalog={x["id"]:x for x in catalog_load()}
    row=catalog[topic]
    for lang in LANGS:
        for platform in PLATFORMS:
            slot=root/lang/platform
            if not slot.is_dir() or slot.is_symlink() or any(x.name!=".gitkeep" or x.is_symlink() for x in slot.iterdir()):
                raise ValueError("Refuse to overwrite a non-empty edition: "+str(slot))
    entry=DATA[topic]
    decks=entry["decks"]
    schema=jsonschema.Draft202012Validator(load(SKILL/"assets/content.schema.json"))
    ps=jsonschema.Draft202012Validator(load(ROOT/"schemas/publication.schema.json"))
    for lang in LANGS:
        d=decks[lang]
        schema.validate(d)
        if d["source"]!=row["source"]["url"]:raise ValueError("Source mismatch")
    a,b=(structural(decks[l]) for l in LANGS)
    if a!=b:raise ValueError(json.dumps(mismatch_diagnostics(a,b),ensure_ascii=False))
    if conflicts(decks):raise ValueError("explicit bilingual semantic conflict")
    with tempfile.TemporaryDirectory(prefix="blocked-geometry-") as tmp:
        staged=Path(tmp)/"staged"; files=[]; signatures={lang:set() for lang in LANGS}
        for lang in LANGS:
            for platform in PLATFORMS:
                dest=staged/lang/platform;dest.mkdir(parents=True)
                d=copy.deepcopy(decks[lang]);d["platform"]=platform
                dump(dest/"content.json",d);files.append(dest/"content.json")
                run(sys.executable,SKILL/"scripts/layout_planner.py",dest/"content.json")
                run(sys.executable,SKILL/"scripts/communication.py",dest/"content.json")
                run(sys.executable,SKILL/"scripts/build.py",dest/"content.json","--out",dest/"note.html")
                try:run(sys.executable,SKILL/"scripts/export.py",dest/"note.html","--out",dest/"png")
                except subprocess.CalledProcessError:
                    p=dest/"png/manifest.json"
                    if p.exists():print("FAILED EXPORT:",topic,lang,platform,json.dumps(load(p)["pages"],ensure_ascii=False),flush=True)
                    raise
                mf=load(dest/"png/manifest.json"); names=[f"card-{i:02d}.png" for i in range(1,len(d["cards"])+1)]
                if mf["status"]!="PASS" or len(mf["pages"])!=len(names) or [x["name"] for x in mf["files"]]!=names or {p.name for p in (dest/"png").glob("*.png")}!=set(names) or any(sha(dest/"png"/x["name"])!=x["sha256"] for x in mf["files"]):raise ValueError("Export manifest mismatch")
                check_assets(dest)
                signatures[lang].add(body_html_signature(dest,d))
                variant=("xhs" if platform=="xiaohongshu" else platform)+"-"+lang.lower()
                pub={"schema_version":1,"topic_id":topic,"variant":variant,"title":d["title"],"platform":platform,"language":lang,"status":"reviewing","review":{"math":"pending","visual":"pending","evidence":"review.md"}}
                ps.validate(pub);dump(dest/"publication.json",pub)
                (dest/"review.md").write_text(f"# Editorial recovery: {topic}\n\nSource: {row['source']['url']} (row {row['source']['row']}). Original teaching examples authored for this recovery.\n\n{entry['evidence']}\n\nEdition: {lang}/{platform}\n- Content SHA-256: {sha(dest/'content.json')}\n- HTML SHA-256: {sha(dest/'note.html')}\n- PNG manifest SHA-256: {sha(dest/'png/manifest.json')}\n- Schema, communication, deterministic export and manifest: PASS.\n- Independent Pi math review: NOT_RUN. Human visual review: NOT_RUN.\n- Both publication reviews remain pending. Local queue and seals were not changed.\n",encoding="utf-8")
        run(sys.executable,SKILL/"scripts/check_variants.py",*files)
        if any(len(x)!=1 for x in signatures.values()):raise ValueError("platform HTML drift")
        if apply:
            backup=Path(tmp)/"backup";shutil.copytree(root,backup)
            try:
                for lang in LANGS:
                    for platform in PLATFORMS:
                        slot=root/lang/platform
                        if any(x.name!=".gitkeep" for x in slot.iterdir()):raise ValueError("Slot changed during render")
                        shutil.copytree(staged/lang/platform,slot,dirs_exist_ok=True)
            except BaseException:
                shutil.rmtree(root);shutil.copytree(backup,root);raise
        print(topic+": six editions rendered; "+("applied" if apply else "dry-run"),flush=True)
if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--topic",choices=sorted(DATA),required=True);p.add_argument("--apply",action="store_true");a=p.parse_args();process(a.topic,a.apply)
