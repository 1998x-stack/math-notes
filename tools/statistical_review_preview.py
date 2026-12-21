#!/usr/bin/env python3
"""Create review-only six-edition statistics previews; never mutate notes or queue."""
import argparse, copy, hashlib, json, subprocess, sys
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
SKILL=ROOT/".pi/skills/math-note-design"
sys.path.insert(0,str(ROOT))
from scripts.bundle import validate_bundle
from scripts.semantic_parity import conflicts
from scripts.workflow import check_assets, body_html_signature

TOPICS={"PRI-G04-S1-C06-001":"primary","SUP-JUN-008":"middle-school","SUP-PRI-033":"primary"}
def read(p):return json.loads(p.read_text(encoding="utf-8"))
def write(p,v):p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
def run(*args):subprocess.run([sys.executable,*map(str,args)],cwd=ROOT,check=True)
def prepare(topic):
    decks=read(ROOT/"scripts/recovery_candidates"/(topic+".json"))
    for lang,d in decks.items():
        if topic=="SUP-JUN-008":
            c=d["cards"][2]
            del c["figure_scene"]
            c["figure_spec"]={"kind":"boxplot-eight","v1":2,"v2":4,"v3":5,"v4":7,"v5":9,"v6":10,"v7":12,"v8":15,"quartiles":"median-halves-even","whiskers":"min-max"}
        elif topic=="SUP-PRI-033":
            c=d["cards"][1]
            del c["figure_scene"]
            c["figure_spec"]={"kind":"truncated-bar-pair","a":90,"b":100,"baseline":80,"y_max":120,"left_step":20,"right_step":10}
            c["layout"]="visual"
            c["caption"]="两图数据均为90、100；右轴从80起，柱高为10、20。" if lang=="zh-CN" else "Both charts: 90, 100; right starts at 80; heights 10, 20."
    validate_bundle(decks,{"routing":{"stage":TOPICS[topic],"mode":"student-feed","content_type":"notes"}})
    if conflicts(decks):raise ValueError("explicit bilingual semantic conflict")
    return decks

def preview(topic, output):
    decks=prepare(topic)
    topicdir=output/topic
    topicdir.mkdir(parents=True,exist_ok=False)
    files=[]; results=[]; signatures={lang:set() for lang in decks}
    for lang,deck in decks.items():
        for platform in ("xiaohongshu","douyin","wechat"):
            dest=topicdir/lang/platform;dest.mkdir(parents=True)
            d=copy.deepcopy(deck);d["platform"]=platform
            source=dest/"content.json";write(source,d);files.append(source)
            run(SKILL/"scripts/layout_planner.py",source)
            run(SKILL/"scripts/communication.py",source)
            run(SKILL/"scripts/build.py",source,"--out",dest/"note.html")
            run(SKILL/"scripts/export.py",dest/"note.html","--out",dest/"png")
            m=read(dest/"png/manifest.json")
            assert m["status"]=="PASS" and len(m["pages"])==len(d["cards"]),m
            names=[f"card-{i:02d}.png" for i in range(1,len(d["cards"])+1)]
            assert [f["name"] for f in m["files"]]==names
            for f in m["files"]:
                assert hashlib.sha256((dest/"png"/f["name"]).read_bytes()).hexdigest()==f["sha256"]
            check_assets(dest)
            signatures[lang].add(body_html_signature(dest,d))
            results.append({"language":lang,"platform":platform,"cards":len(d["cards"]),"status":"PASS"})
    run(SKILL/"scripts/check_variants.py",*files)
    assert len(results)==6 and all(len(s)==1 for s in signatures.values())
    write(topicdir/"preview-evidence.json",{"topic":topic,"status":"PASS","editions":results,"independent_math":"NOT_RUN","human_visual":"NOT_RUN","publication":"NONE"})
    print(topic, "six review-only editions PASS",flush=True)
if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--topic",choices=TOPICS,required=True)
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    output=a.output.resolve()
    if output==ROOT or ROOT in output.parents:
        raise ValueError("preview output must be outside the repository")
    preview(a.topic,output)
