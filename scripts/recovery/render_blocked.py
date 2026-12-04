"""One-off editorial recovery; no Pi or human review is asserted."""
from pathlib import Path
import json, shutil, subprocess, sys, tempfile
from copy import deepcopy
from scripts.core import ROOT, SKILL, atomic_json, sha
from scripts.bundle import structural, mismatch_diagnostics
from scripts.workflow import check_assets, body_html_signature
from catalog import load, note_dir, variant_id, LANGUAGE_SLOTS, PLATFORM_SLOTS
import jsonschema

IDS=("PRI-G01-S1-C04-001","PRI-G01-S2-C04-001")
HERE=Path(__file__).resolve().parent

def run(script,*args):
    subprocess.run([sys.executable,str(SKILL/"scripts"/script),*map(str,args)],check=True,timeout=180)

def main():
    byid={r["id"]:r for r in load()}
    schema=jsonschema.Draft202012Validator(json.loads((SKILL/"assets/content.schema.json").read_text()))
    pubschema=jsonschema.Draft202012Validator(json.loads((ROOT/"schemas/publication.schema.json").read_text()))
    plan=[]
    with tempfile.TemporaryDirectory(prefix="math-notes-recovery-") as tmp:
        work=Path(tmp)
        for rid in IDS:
            bundle=json.loads((HERE/(rid+".json")).read_text())
            assert set(bundle)=={"zh-CN","en"}
            if structural(bundle["zh-CN"])!=structural(bundle["en"]):
                raise ValueError(str(mismatch_diagnostics(structural(bundle["zh-CN"]),structural(bundle["en"]))))
            files=[]; signatures={}
            for lang in LANGUAGE_SLOTS:
                for platform in PLATFORM_SLOTS:
                    dest=note_dir(byid[rid])/lang/platform
                    assert dest.is_dir() and not dest.is_symlink() and all(p.name==".gitkeep" for p in dest.iterdir()), f"Refusing to overwrite {dest}"
                    deck=deepcopy(bundle[lang]); deck["platform"]=platform
                    schema.validate(deck)
                    variant=variant_id(platform,lang)
                    out=work/rid/variant;out.mkdir(parents=True)
                    atomic_json(out/"content.json",deck)
                    run("communication.py",out/"content.json")
                    run("build.py",out/"content.json","--out",out/"note.html")
                    run("export.py",out/"note.html","--out",out/"png","--scale","1")
                    check_assets(out)
                    signatures.setdefault(lang,set()).add(body_html_signature(out,deck))
                    (out/"review.md").write_text(
                        "# Editorial recovery "+rid+"\n\n"
                        "Source: scripts/recovery/"+rid+".json and prior committed Agent review evidence.\n"
                        "Editorial revision addresses the recorded coverage and exercise defects.\n"
                        "Content SHA-256: "+sha(out/"content.json")+"\n"
                        "HTML SHA-256: "+sha(out/"note.html")+"\n"
                        "PNG manifest SHA-256: "+sha(out/"png/manifest.json")+"\n"
                        "Schema, communication, deterministic browser export and PNG integrity: PASS.\n"
                        "Independent Pi mathematics review: NOT_RUN on revised material.\n"
                        "Human visual and cross-edition visual review: NOT_RUN.\n"
                        "Editorial state remains reviewing.\n",encoding="utf-8")
                    pub={"schema_version":1,"topic_id":rid,"variant":variant,"title":byid[rid]["title"],"platform":platform,"language":lang,"status":"reviewing","skill_version":"4.0.0","review":{"math":"pending","visual":"pending","evidence":"review.md"}}
                    pubschema.validate(pub);atomic_json(out/"publication.json",pub)
                    files.append(out/"content.json");plan.append((out,dest))
            run("check_variants.py",*files)
            if any(len(v)!=1 for v in signatures.values()):raise ValueError("Platform body drift")
        # Commit-ready content becomes visible only after both complete six-edition sets pass.
        for out,dest in plan:
            for p in out.iterdir():
                if (dest/p.name).exists():raise ValueError("Refusing overwrite "+str(dest/p.name))
                if p.is_dir():shutil.copytree(p,dest/p.name)
                else:shutil.copy2(p,dest/p.name)
        print("Recovered",len(plan),"editions with real Skill exports")

if __name__=="__main__":main()
