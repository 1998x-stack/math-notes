#!/usr/bin/env python3
"""Canonical JSONL catalog validation and reproducible derived exports."""
from __future__ import annotations
import argparse, csv, io, json, re
from collections import defaultdict, Counter
from pathlib import Path
from urllib.parse import quote
ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
TAX = json.loads((DATA / "taxonomy.json").read_text(encoding="utf-8"))
FIELDS = TAX["csv_fields"]
KINDS = {"curriculum", "olympiad", "a_level", "exploration", "supplement"}
LANGUAGE_SLOTS = ("zh-CN", "en")
PLATFORM_SLOTS = ("xiaohongshu", "douyin", "wechat")
SOURCE_URLS = {"https://www.moe.gov.cn/srcsite/A26/s8001/202204/t20220420_619921.html", "https://www.moe.gov.cn/srcsite/A26/s8001/202006/t20200603_462199.html", "https://www.cambridgeinternational.org/Images/697427-2026-2027-syllabus.pdf"}
ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9-]{1,100}$")
ARRAYS = ["formulas", "related_terms", "aliases", "related_topic_ids", "prerequisite_ids", "successor_ids", "legacy_manim_elements"]
STAGES = list(TAX["stages"])
def require(condition, message):
    if not condition:
        raise ValueError(message)
def group(r):
    if r["kind"] == "curriculum":
        return f'{r["stage"]}/g{r["grade"]:02d}'
    if r["kind"] == "olympiad":
        return "primary/olympiad"
    if r["kind"] == "a_level":
        return "senior/a-level"
    return r["stage"] + ("/supplement" if r["kind"]=="supplement" else "/exploration")
def note_dir(r):
    unit=re.sub(r'[\/\\:*?"<>|\x00-\x1f]',"_",r["unit"]).strip().rstrip(". ")
    require(unit not in {"",".",".."},f"{r['id']}: invalid unit directory")
    if r["term"]:
        unit=f's{r["term"]}-c{r["chapter"]:02d}-'+unit
    return ROOT/"notes"/group(r)/unit/r["id"]
def language_slot(language):
    require(language in {"zh-CN","en","en-GB"},"invalid locale")
    return "zh-CN" if language=="zh-CN" else "en"
def variant_id(platform,language):
    require(platform in PLATFORM_SLOTS,"invalid platform")
    return {"xiaohongshu":"xhs","douyin":"douyin","wechat":"wechat"}[platform]+"-"+("zh-cn" if language_slot(language)=="zh-CN" else "en")
def validate_source(row):
    """Bind an imported record to its exact immutable Git blob URL."""
    source = row.get("source", {})
    url = source.get("url")
    commit = source.get("commit")
    if source.get("kind") == "editorial_syllabus_extension":
        require(commit is None and url in SOURCE_URLS, f'{row.get("id")}: exact curriculum URL and commit=null required')
        return
    require(isinstance(commit, str) and re.fullmatch(r"[0-9a-f]{40}", commit), f'{row.get("id")}: source must use an immutable 40-character Git commit')
    repo = source.get("repo")
    path = source.get("path")
    require(isinstance(repo, str) and re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", repo), f'{row.get("id")}: source repo must be a safe owner/repository pair')
    require(isinstance(path, str) and path and not path.startswith("/") and "\\" not in path and all(part not in ("", ".", "..") for part in path.split("/")), f'{row.get("id")}: source path must be a normalized relative path')
    expected = f"https://github.com/{repo}/blob/{commit}/{quote(path, safe='/')}"
    require(url == expected, f'{row.get("id")}: source URL must exactly match repo, immutable commit and path')


def load():
    rows = []
    for path in sorted((DATA / "topics").rglob("*.jsonl")):
        for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            if not line.strip():
                continue
            r = json.loads(line)
            require(isinstance(r, dict), f"{path}:{n}: object required")
            require(r.get("schema_version") == 2, f"{path}:{n}: schema version")
            require(all(k in r for k in FIELDS), f"{path}:{n}: missing field")
            require(isinstance(r["id"], str) and ID.fullmatch(r["id"]), f"{path}:{n}: invalid ID")
            require(isinstance(r["title"], str) and r["title"].strip() and isinstance(r["unit"], str) and r["unit"].strip(), f"{r['id']}: empty title/unit")
            require(r["stage"] in STAGES and r["domain"] in TAX["domains"] and r["kind"] in KINDS, f"{r['id']}: invalid classification")
            require(r["classification_status"] in {"proposed", "reviewed"}, f"{r['id']}: classification status")
            require(r["dependency_status"] in {"unreviewed", "editorial_proposal", "reviewed"}, f"{r['id']}: dependency status")
            require(r["math_review_status"] in {"not_reviewed", "reviewed"}, f"{r['id']}: math status")
            require(r["notes_status"] == "pending", f"{r['id']}: production status is derived from publication manifests; keep catalog pending")
            require(r["description"] is None or isinstance(r["description"], str), f"{r['id']}: description")
            if r["kind"] == "curriculum":
                ranges = {"primary": range(1,7), "junior": range(6,10), "senior": range(10,13)}
                require(type(r["grade"]) is int and r["grade"] in ranges.get(r["stage"], ()), f"{r['id']}: invalid grade")
                require(r["term"] in (1,2) and type(r["chapter"]) is int, f"{r['id']}: invalid term/chapter")
            require(path.relative_to(DATA / "topics").as_posix() == group(r)+".jsonl", f"{r['id']}: wrong shard")
            for k in ARRAYS:
                require(isinstance(r[k], list) and all(isinstance(x, str) for x in r[k]), f"{r['id']}: {k}")
                if k.endswith("_ids"):
                    require(len(r[k]) == len(set(r[k])), f"{r['id']}: duplicate {k}")
            require(isinstance(r["prerequisite_candidates"], list) and all(isinstance(x, dict) and isinstance(x.get("id"), str) and x.get("reason") for x in r["prerequisite_candidates"]), f"{r['id']}: candidate structure")
            source = r["source"]
            require(isinstance(source, dict) and all(source.get(k) for k in ("repo","path","url","kind","state")) and "commit" in source, f"{r['id']}: source")
            if source.get("description_origin")=="editorial_outline":
                require(r["kind"]=="olympiad" and source["state"]=="planned" and "original_description" in source and source["original_description"] is None and source.get("outline_status") in {"proposed","reviewed"} and bool(r["description"]),f"{r['id']}: editorial outline provenance")
            if source["kind"]=="editorial_syllabus_extension":
                require(source["commit"] is None and source["url"] in SOURCE_URLS and source["state"]=="planned",f"{r['id']}: editorial source")
                require(r["kind"] in {"supplement","a_level"} and r["grade"] is None,f"{r['id']}: do not guess grade")
            validate_source(r)
            rows.append(r)
    byid = {r["id"]:r for r in rows}
    require(rows and len(byid)==len(rows), "empty catalog or duplicate IDs")
    for r in rows:
        rid=r["id"]
        for other in r["prerequisite_ids"]+r["successor_ids"]+r["related_topic_ids"]+[x["id"] for x in r["prerequisite_candidates"]]:
            require(other in byid and other != rid, f"{rid}: dangling/self reference {other}")
        for p in r["prerequisite_ids"]:
            require(rid in byid[p]["successor_ids"], f"{rid}: missing reverse link {p}")
        for s in r["successor_ids"]:
            require(rid in byid[s]["prerequisite_ids"], f"{rid}: missing reverse link {s}")
    visiting, done = set(), set()
    def visit(rid):
        require(rid not in visiting, f"dependency cycle at {rid}")
        if rid in done: return
        visiting.add(rid)
        for p in byid[rid]["prerequisite_ids"]: visit(p)
        visiting.remove(rid); done.add(rid)
    for rid in byid: visit(rid)
    return sorted(rows, key=lambda r:(STAGES.index(r["stage"]), r["grade"] or 99, r["term"] or 99, r["chapter"] or 99, r["id"]))
def jsonl(rows):
    return "".join(json.dumps(r, ensure_ascii=False, separators=(",",":"))+"\n" for r in rows)
def cell(x):
    if x is None: return ""
    if isinstance(x,(list,dict)): return json.dumps(x,ensure_ascii=False,separators=(",",":"))
    return str(x)
def csv_text(rows):
    out=io.StringIO(newline="")
    out.write(",".join(FIELDS)+"\r\n")
    w=csv.writer(out, quoting=csv.QUOTE_ALL, lineterminator="\r\n")
    for r in rows: w.writerow([cell(r[k]) for k in FIELDS])
    return "\ufeff"+out.getvalue()
def expected_views(rows):
    grades, domains=defaultdict(list),defaultdict(list)
    for r in rows:
        grades[group(r)].append(r); domains[r["domain"]].append(r)
    for g, rr in grades.items():
        yield DATA/"views"/"by-grade"/(g+".csv"), rr, "csv"
    for d, rr in domains.items():
        yield DATA/"views"/"by-domain"/(d+".csv"), rr, "csv"
        yield DATA/"views"/"by-domain"/(d+".jsonl"), rr, "jsonl"
def views(rows, write=False):
    expected=set()
    for path,rr,kind in expected_views(rows):
        expected.add(path)
        if write:
            path.parent.mkdir(parents=True,exist_ok=True)
            path.write_bytes((csv_text(rr) if kind=="csv" else jsonl(rr)).encode("utf-8"))
        else:
            require(path.is_file(), f"missing {path}")
            if kind=="jsonl":
                actual=[json.loads(x) for x in path.read_text(encoding="utf-8").splitlines() if x.strip()]
                require(sorted(actual,key=lambda x:x["id"])==sorted(rr,key=lambda x:x["id"]),f"stale {path}")
            else:
                with path.open(encoding="utf-8-sig",newline="") as f:
                    reader=csv.DictReader(f); actual=list(reader)
                    require(reader.fieldnames==FIELDS, f"wrong CSV columns {path}")
                expected_rows=[{k:cell(r[k]) for k in FIELDS} for r in rr]
                require(sorted(actual,key=lambda x:x["id"])==sorted(expected_rows,key=lambda x:x["id"]),f"stale {path}")
    actual=set(p for p in (DATA/"views").rglob("*") if p.suffix in {".csv",".jsonl"})
    if write:
        for p in actual-expected:p.unlink()
    else:require(actual==expected,"unexpected derived view")
def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--write-views", action="store_true")
    args=parser.parse_args()
    rows=load(); views(rows,args.write_views)
    print(json.dumps({"topics":len(rows),"grade_groups":len({group(r) for r in rows}),"domains":len({r["domain"] for r in rows}),"edges":sum(len(r["prerequisite_ids"]) for r in rows),"candidates":sum(len(r["prerequisite_candidates"]) for r in rows)},ensure_ascii=False))
if __name__=="__main__":main()
