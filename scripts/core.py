"""Canonical catalog adapter, fingerprints and safe local promotion."""
from __future__ import annotations
import hashlib, json, os, re, stat, sys, tempfile
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
HERE = ROOT / "scripts"
STATE = HERE / "state" / "bundle-v2"
SKILL = ROOT / ".pi" / "skills" / "math-note-design"
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT / "tools"))

class Blocked(Exception): pass
class Retryable(Exception): pass
class UnsafeRuntime(Blocked): pass

def read(p): return json.loads(Path(p).read_text(encoding="utf-8"))
def canonical(v): return json.dumps(v, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
def digest(v): return hashlib.sha256(canonical(v).encode()).hexdigest()
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def atomic_json(p, v):
    p = Path(p)
    p.parent.mkdir(parents=True, exist_ok=True)
    fd, name = tempfile.mkstemp(dir=p.parent, prefix=".tmp-")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(v, f, ensure_ascii=False, indent=2)
            f.write("\n"); f.flush(); os.fsync(f.fileno())
        os.replace(name, p)
        dfd=os.open(p.parent,os.O_RDONLY)
        try: os.fsync(dfd)
        finally: os.close(dfd)
    finally:
        if os.path.exists(name): os.unlink(name)

def config(path=None):
    c = read(HERE / "config/default.json")
    if path:
        x = read(path)
        if set(x)-set(c): raise ValueError("unknown config keys: "+str(set(x)-set(c)))
        c.update(x)
    if c["model"] != "iagent/standard" or c["thinking"] != "high":
        raise ValueError("required model: iagent/standard, thinking: high")
    if type(c["concurrency"]) is not int or not 1 <= c["concurrency"] <= 2:
        raise ValueError("concurrency must be 1 or 2")
    for k in ("timeout","render_timeout","repair_rounds","infra_retries"):
        if type(c[k]) is not int or c[k] < (1 if "timeout" in k else 0): raise ValueError(k)
    if c["mode"] not in ("student-feed","classroom","editorial","parent-feed"): raise ValueError("mode")
    if c["visual"] not in ("agent","manual") or c["scale"] not in (1,2): raise ValueError("visual/scale")
    if c["cross_level_stage"] not in ("primary","middle-school","high-school","a-level"): raise ValueError("cross_level_stage")
    if not isinstance(c["credential_env"],list) or not c["credential_env"] or any(not isinstance(x,str) or not re.fullmatch(r"[A-Z_][A-Z0-9_]*",x) for x in c["credential_env"]): raise ValueError("credential_env")
    if not isinstance(c["network"],str) or c["network"] in ("host","none") or c["network"].startswith("container:"): raise ValueError("dedicated or bridge Docker network required")
    if not isinstance(c["image"],str) or not c["image"] or c["image"].startswith("-"): raise ValueError("invalid image")
    return c

def skill_digest():
    paths = [SKILL/"SKILL.md"]
    for folder in ("references","assets","scripts"):
        paths += [p for p in (SKILL/folder).rglob("*") if p.is_file() and "__pycache__" not in p.parts and p.suffix != ".pyc"]
    paths += list((HERE/"prompts").glob("*.md")) + list(HERE.glob("*.py"))
    paths += [ROOT/"AGENTS.md", ROOT/"schemas/publication.schema.json", ROOT/"schemas/topic.schema.json", ROOT/"tools/catalog.py"]
    return digest([(str(p.relative_to(ROOT)),sha(p)) for p in sorted(paths)])

def plan(c, topic=None, stage=None):
    import catalog
    rows = catalog.load()
    sd = skill_digest()
    result = []
    byid = {r["id"]:r for r in rows}
    seen=set(); ordered=[]
    def visit(r):
        if r["id"] in seen: return
        seen.add(r["id"])
        for i in r["prerequisite_ids"]: visit(byid[i])
        ordered.append(r)
    for r in rows: visit(r)
    for r in ordered:
        if topic and r["id"] != topic: continue
        if stage and r["stage"] != stage: continue
        skill_stage = "a-level" if r["kind"]=="a_level" else {"primary":"primary","junior":"middle-school","senior":"high-school","cross-level":c["cross_level_stage"]}[r["stage"]]
        editions=[]
        for l in catalog.LANGUAGE_SLOTS:
            for p in catalog.PLATFORM_SLOTS:
                dest=catalog.note_dir(r)/catalog.language_slot(l)/p
                editions.append({"variant":catalog.variant_id(p,l),"language":l,"platform":p,"dest":dest.relative_to(ROOT).as_posix()})
        packet = {"topic":r,"topic_id":r["id"],"key":r["id"],"editions":editions,
                  "routing":{"stage":skill_stage,"mode":c["mode"],"content_type":"notes"},
                  "source_hash":digest(r),"skill_hash":sd,
                  "prerequisites":[{"id":i,"title":byid[i]["title"],"status":r["dependency_status"]} for i in r["prerequisite_ids"]],
                  "runtime":{"model":c["model"],"thinking":c["thinking"],"visual":c["visual"],"scale":c["scale"],"image":c["image"]}}
        packet["fingerprint"]=digest(packet)
        result.append(packet)
    if topic and not result: raise ValueError("unknown topic or filter mismatch")
    return result

def edition_packets(packet):
    import catalog
    editions=packet["editions"]
    pairs=[(e["language"],e["platform"]) for e in editions]
    if len(editions)!=6 or set(pairs)!={(l,p) for l in catalog.LANGUAGE_SLOTS for p in catalog.PLATFORM_SLOTS} or len({e["dest"] for e in editions})!=6:
        raise Blocked("bundle must contain exactly six distinct edition slots")
    return [{**packet,"variant":e["variant"],"dest":e["dest"],
             "routing":{**packet["routing"],"language":e["language"],"platform":e["platform"]}}
            for e in packet["editions"]]

def assert_current(packet):
    import catalog
    if packet["key"]!=packet["topic_id"] or packet["topic"]["id"]!=packet["topic_id"] or digest({k:v for k,v in packet.items() if k!="fingerprint"})!=packet["fingerprint"]:
        raise Blocked("packet identity or fingerprint mismatch")
    row=next((r for r in catalog.load() if r["id"]==packet["topic_id"]),None)
    if row is None or digest(row)!=packet["source_hash"]: raise Blocked("catalog topic changed since planning")
    if skill_digest()!=packet["skill_hash"]: raise Blocked("Skill, prompts or runner changed since planning")

def guard_dest(packet):
    import catalog
    r=packet["topic"]; q=packet["routing"]
    dest=catalog.note_dir(r)/catalog.language_slot(q["language"])/q["platform"]
    if catalog.variant_id(q["platform"],q["language"])!=packet["variant"] or dest.relative_to(ROOT).as_posix()!=packet["dest"]: raise Blocked("destination or variant mismatch")
    for p in (dest,*dest.parents):
        if p==ROOT: break
        if p.is_symlink(): raise Blocked("symlink in destination: "+str(p))
    if not dest.is_relative_to(ROOT/"notes") or not dest.is_dir(): raise Blocked("missing or invalid scaffold")
    return dest

def inventory(base):
    base=Path(base)
    if base.is_symlink() or not base.is_dir(): raise Blocked("invalid artifact root")
    out={}
    for p in base.rglob("*"):
        if p.is_symlink(): raise Blocked("symlink in artifacts")
        if p.is_dir():
            if p.relative_to(base).as_posix()!="png": raise Blocked("unexpected artifact directory")
            continue
        if not stat.S_ISREG(p.stat().st_mode): raise Blocked("non-regular artifact")
        rel=p.relative_to(base).as_posix()
        if rel not in {"content.json","note.html","review.md","publication.json","png/manifest.json"} and not re.fullmatch(r"png/card-\d{2}\.png",rel):
            raise Blocked("unexpected artifact "+rel)
        out[rel]=sha(p)
    return out

def preflight(packet, src):
    dest=guard_dest(packet); src=Path(src); expected=inventory(src)
    required={"content.json","note.html","review.md","publication.json","png/manifest.json"}
    if not required<=expected.keys() or not any(x.endswith(".png") for x in expected): raise Blocked("incomplete artifacts")
    existing={}
    for p in dest.rglob("*"):
        if p.is_symlink(): raise Blocked("symlink in existing slot")
        rel=p.relative_to(dest).as_posix()
        if p.is_dir():
            if rel!="png": raise Blocked("unexpected existing directory")
            continue
        if not stat.S_ISREG(p.stat().st_mode): raise Blocked("unexpected existing special file")
        if rel==".gitkeep": continue
        existing[rel]=sha(p)
    if any(expected.get(k)!=v for k,v in existing.items()): raise Blocked("existing edition differs; never overwrite")
    if "publication.json" in existing and set(existing)!=set(expected): raise Blocked("existing manifest with incomplete edition")
    return dest,src,expected,existing

def copy_missing(dest,src,rel,expected,existing):
    if rel in existing: return
    p=dest/rel
    p.parent.mkdir(parents=True,exist_ok=True)
    # Temp file outside notes so abrupt interruption cannot leave stray files there.
    fd,tmp=tempfile.mkstemp(dir=src.parent,prefix=".promote-")
    try:
        with os.fdopen(fd,"wb") as f:
            f.write((src/rel).read_bytes()); f.flush(); os.fsync(f.fileno())
        if sha(tmp)!=expected[rel]: raise Blocked("artifact changed during promotion")
        os.link(tmp,p)
        dfd=os.open(p.parent,os.O_RDONLY)
        try: os.fsync(dfd)
        finally: os.close(dfd)
    finally: os.unlink(tmp)

def promote_bundle(packet, ready):
    """All six slots preflight before any write, all manifests last.
    A crash can leave partial files; sealed hashes allow exact recovery.
    No cross-filesystem atomic transaction is claimed.
    """
    plans=[preflight(e,Path(ready)/e["variant"]) for e in edition_packets(packet)]
    for dest,src,expected,existing in plans:
        for rel in sorted(expected):
            if rel!="publication.json": copy_missing(dest,src,rel,expected,existing)
    for dest,src,expected,existing in plans:
        copy_missing(dest,src,"publication.json",expected,existing)
    return {e["variant"]:inventory(Path(ready)/e["variant"]) for e in edition_packets(packet)}
