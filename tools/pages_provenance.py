#!/usr/bin/env python3
"""Stamp a built Pages artifact and verify the exact deployed revision over HTTPS."""
import argparse, hashlib, json, re, time
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.parse import quote, urlsplit
BASE="https://1998x-stack.github.io/math-notes/"
MARKER="data/deployment.json"
REQUIRED=("index.html","dashboard/index.html","catalog/index.html","examples/index.html",
          "grades/primary/g01/index.html","topics/PRI-G01-S1-C01-001/index.html",
          "topics/PRI-G01-S2-C04-002/index.html","data/stats.json","data/publication-status.json","assets/library.css","assets/library.js")
def sha(b):return hashlib.sha256(b).hexdigest()
def safe_route(p):
    return isinstance(p,str) and not p.startswith("/") and all(x not in ("",".","..") for x in p.split("/")) and "\\" not in p
def stamp(site,revision):
    routes=list(REQUIRED)
    for pattern in ("downloads/demo/**/note.html","downloads/demo/**/*.png","downloads/demo/**/*.zip"):
        candidates=sorted(site.glob(pattern))
        if not candidates:raise ValueError("Missing demo asset: "+pattern)
        routes.append(candidates[0].relative_to(site).as_posix())
    # Verify every available edition HTML plus PNG/ZIP of one edition per topic.
    statuses=json.loads((site/"data/publication-status.json").read_text(encoding="utf-8"))
    stats=json.loads((site/"data/stats.json").read_text(encoding="utf-8"))
    available=[v for v in statuses if v["available"]]
    if len(available)!=stats["published_variants"]:raise ValueError("Available edition count mismatch")
    seen=set()
    for v in available:
        topic=v["topic_id"]; route="downloads/"+topic+"/"+v["variant"]
        routes.append(route+"/note.html")
        if topic not in seen:
            seen.add(topic)
            routes.extend((route+"/card-01.png",route+"/images.zip"))
    if len(seen)!=stats["published_topics"]:raise ValueError("Available topic count mismatch")
    manifest={"revision":revision,"routes":{p:sha((site/p).read_bytes()) for p in routes}}
    (site/MARKER).write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print("Stamped",revision,len(routes),"representative routes")
def get(path,revision):
    if not safe_route(path):raise ValueError("unsafe route")
    url=BASE+quote(path,safe="/")+"?rev="+revision
    req=Request(url,headers={"Cache-Control":"no-cache","Accept-Encoding":"identity","User-Agent":"MathNotes-Pages-Verification/1.0"})
    with urlopen(req,timeout=20) as response:
        actual=urlsplit(response.geturl())
        if response.status!=200 or actual.scheme!="https" or actual.netloc!="1998x-stack.github.io" or not actual.path.startswith("/math-notes/"):
            raise ValueError("unexpected response "+str(response.status))
        return response.read()
def verify(revision):
    for attempt in range(8):
        try:
            manifest=json.loads(get(MARKER,revision))
            if manifest.get("revision")!=revision:raise ValueError("Deployed revision differs: "+str(manifest.get("revision")))
            routes=manifest["routes"]
            if not set(REQUIRED)<=set(routes) or len(routes)<len(REQUIRED)+3:raise ValueError("incomplete route manifest")
            statuses=json.loads(get("data/publication-status.json",revision))
            stats=json.loads(get("data/stats.json",revision))
            available=[v for v in statuses if v["available"]]
            if len(available)!=stats["published_variants"]:raise ValueError("Live edition count mismatch")
            seen=set()
            for v in available:
                topic=v["topic_id"]; route="downloads/"+topic+"/"+v["variant"]
                if route+"/note.html" not in routes:raise ValueError("Missing live edition "+route)
                if topic not in seen:
                    seen.add(topic)
                    if not {route+"/card-01.png",route+"/images.zip"}<=set(routes):raise ValueError("Missing live topic assets "+route)
            if len(seen)!=stats["published_topics"]:raise ValueError("Live topic count mismatch")
            for path,expected in routes.items():
                if not re.fullmatch(r"[0-9a-f]{64}",expected) or sha(get(path,revision))!=expected:raise ValueError("Hash mismatch: "+path)
                print("HTTP 200 SHA-256 PASS",path,flush=True)
            print("Live deployment verified",revision,flush=True)
            return
        except Exception as exc:
            print("Live attempt",attempt+1,"not verified:",str(exc),flush=True)
            if attempt==7:raise
            time.sleep(5*(attempt+1))
if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("action",choices=("stamp","verify"));p.add_argument("--revision",required=True);p.add_argument("--site",type=Path,default=Path("_site"));a=p.parse_args()
    if not re.fullmatch(r"[0-9a-f]{40}",a.revision):p.error("revision must be a 40-character Git SHA")
    if a.action=="stamp":stamp(a.site,a.revision)
    else:verify(a.revision)
