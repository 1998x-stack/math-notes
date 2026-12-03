"""Canonical catalog adapter, fingerprints and safe local promotion."""
from __future__ import annotations
import hashlib, json, os, re, stat, sys, tempfile
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
HERE = ROOT / "scripts"
STATE = HERE / "state"
SKILL = ROOT / ".pi" / "skills" / "math-note-design"
sys.path.insert(0, str(ROOT / "tools"))

class Blocked(Exception): pass
class Retryable(Exception): pass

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
    if c["language"] not in ("zh-CN","en","en-GB") or c["platform"] not in ("xiaohongshu","douyin","wechat"): raise ValueError("routing")
    if c["mode"] not in ("student-feed","classroom","editorial","parent-feed"): raise ValueError("mode")
    if c["visual"] not in ("agent","manual") or c["scale"] not in (1,2): raise ValueError("visual/scale")
    if c["cross_level_stage"] not in ("primary","middle-school","high-school","a-level"): raise ValueError("cross_level_stage")
    if not isinstance(c["credential_env"],list) or any(not re.fullmatch(r"[A-Z_][A-Z0-9_]*",x) for x in c["credential_env"]): raise ValueError("credential_env")
    return c

def skill_digest():
    paths = [SKILL/"SKILL.md"]
    for folder in ("references","assets","scripts"):
        paths += [p for p in (SKILL/folder).rglob("*") if p.is_file() and "__pycache__" not in p.parts and p.suffix != ".pyc"]
    paths += list((HERE/"prompts").glob("*.md"))
    return digest([(str(p.relative_to(ROOT)),sha(p)) for p in sorted(paths)])

def plan(c, topic=None, stage=None, all_editions=False):
    import catalog
    rows = catalog.load()
    sd = skill_digest()
    result = []
    editions = [(c["language"],c["platform"])]
    if all_editions: editions = [(l,p) for l in catalog.LANGUAGE_SLOTS for p in catalog.PLATFORM_SLOTS]
    # Prefer known prerequisite order; candidates never create edges.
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
        for l,p in editions:
            dest = catalog.note_dir(r)/catalog.language_slot(l)/p
            variant = catalog.variant_id(p,l)
            packet = {"topic":r,"topic_id":r["id"],"variant":variant,"dest":dest.relative_to(ROOT).as_posix(),
                      "routing":{"language":l,"platform":p,"stage":skill_stage,"mode":c["mode"],"content_type":"notes"},
                      "source_hash":digest(r),"skill_hash":sd,
                      "prerequisites":[{"id":i,"title":byid[i]["title"],"status":r["dependency_status"]} for i in r["prerequisite_ids"]],
                      "runtime":{"model":c["model"],"thinking":c["thinking"],"visual":c["visual"],"scale":c["scale"]}}
            packet["key"]=r["id"]+":"+variant
            packet["fingerprint"]=digest(packet)
            result.append(packet)
    if topic and not result: raise ValueError("unknown topic or filter mismatch")
    return result

def guard_dest(packet):
    import catalog
    r=packet["topic"]; q=packet["routing"]
    dest=catalog.note_dir(r)/catalog.language_slot(q["language"])/q["platform"]
    if dest.relative_to(ROOT).as_posix()!=packet["dest"]: raise Blocked("destination mismatch")
    for p in (dest,*dest.parents):
        if p==ROOT: break
        if p.is_symlink(): raise Blocked("symlink in destination: "+str(p))
    if not dest.is_relative_to(ROOT/"notes") or not dest.is_dir(): raise Blocked("missing or invalid scaffold")
    return dest

def inventory(base):
    base=Path(base)
    out={}
    for p in base.rglob("*"):
        if p.is_symlink(): raise Blocked("symlink in artifacts")
        if p.is_dir(): continue
        if not stat.S_ISREG(p.stat().st_mode): raise Blocked("non-regular artifact")
        rel=p.relative_to(base).as_posix()
        if rel not in {"content.json","note.html","review.md","publication.json","png/manifest.json"} and not re.fullmatch(r"png/card-\d{2}\.png",rel):
            raise Blocked("unexpected artifact "+rel)
        out[rel]=sha(p)
    return out

def promote(packet, src):
    """No-overwrite promotion. Existing byte-identical partial files can be resumed.
    publication.json is always written last; caller holds exclusive run lock.
    """
    dest=guard_dest(packet); src=Path(src); expected=inventory(src)
    required={"content.json","note.html","review.md","publication.json","png/manifest.json"}
    if not required<=expected.keys() or not any(x.endswith(".png") for x in expected): raise Blocked("incomplete artifacts")
    existing={}
    for p in dest.rglob("*"):
        if p.is_symlink(): raise Blocked("symlink in existing slot")
        if p.is_dir(): continue
        if not p.is_file(): raise Blocked("unexpected existing special file")
        rel=p.relative_to(dest).as_posix()
        if rel==".gitkeep": continue
        existing[rel]=sha(p)
    if any(expected.get(k)!=v for k,v in existing.items()): raise Blocked("existing edition differs; never overwrite")
    if "publication.json" in existing and set(existing)!=set(expected): raise Blocked("existing manifest with incomplete edition")
    for rel in sorted(expected, key=lambda x:(x=="publication.json",x)):
        p=dest/rel
        if rel in existing: continue
        p.parent.mkdir(parents=True,exist_ok=True)
        fd,tmp=tempfile.mkstemp(dir=p.parent,prefix=".promote-")
        try:
            with os.fdopen(fd,"wb") as f:
                f.write((src/rel).read_bytes()); f.flush(); os.fsync(f.fileno())
            os.link(tmp,p) # atomic create, refuses overwrite
        finally: os.unlink(tmp)
    return expected
