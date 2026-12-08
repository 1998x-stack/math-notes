#!/usr/bin/env python3
"""Read-only corpus audit. Rule hits are candidates for adjudication, not truth labels."""
import argparse
from collections import Counter
import json
from pathlib import Path
import subprocess
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import catalog
from scripts.bundle import structural
from scripts.semantic_parity import conflicts,measurement_advisories,claim_advisories
from scripts.core import digest

LANGS=("zh-CN","en")
PLATFORMS=("xiaohongshu","douyin","wechat")

def audit():
    counts=Counter(); hits=Counter(); findings=[]; expected=set()
    rows=catalog.load()
    for row in rows:
        topic=row["id"]; root=catalog.note_dir(row); decks={}
        counts["catalog_topics"]+=1
        for lang in LANGS:
            for platform in PLATFORMS:
                path=root/catalog.language_slot(lang)/platform/"content.json"
                expected.add(path.relative_to(ROOT).as_posix())
                if not path.is_file():continue
                counts["content_files"]+=1
                try:
                    d=json.loads(path.read_text(encoding="utf-8"))
                    if d["language"]!=lang or d["platform"]!=platform or not isinstance(d["cards"],list):
                        raise ValueError("routing")
                    decks[(lang,platform)]=d
                except (OSError,ValueError,TypeError,KeyError):
                    findings.append({"topic":topic,"code":"CONTENT_INVALID","language":lang,"platform":platform})
                    hits["CONTENT_INVALID"]+=1
        if not decks:continue
        counts["topics_with_content"]+=1
        if len(decks)==6:counts["complete_six_decks"]+=1
        else:
            hits["INCOMPLETE_SIX_DECKS"]+=1
            findings.append({"topic":topic,"code":"INCOMPLETE_SIX_DECKS","valid_decks":len(decks)})
        for lang in LANGS:
            available=[{k:v for k,v in d.items() if k!="platform"} for (l,p),d in decks.items() if l==lang]
            if available and any(x!=available[0] for x in available[1:]):
                hits["PLATFORM_DRIFT"]+=1;findings.append({"topic":topic,"code":"PLATFORM_DRIFT","language":lang})
        if not all((l,"xiaohongshu") in decks for l in LANGS):continue
        counts["bilingual_pairs"]+=1
        b={l:decks[(l,"xiaohongshu")] for l in LANGS}
        counts["canonical_cards"]+=sum(len(d["cards"]) for d in b.values())
        counts["symbolic_cards"]+=sum("symbolic_claim" in c for d in b.values() for c in d["cards"] if isinstance(c,dict))
        try:
            if structural(b["zh-CN"])!=structural(b["en"]):
                hits["STRUCTURAL_PARITY"]+=1;findings.append({"topic":topic,"code":"STRUCTURAL_PARITY"})
            issues=conflicts(b)+measurement_advisories(b)+claim_advisories(b)
            if issues:counts["topics_with_semantic_hits"]+=1
            for issue in issues:
                hits[issue["code"]]+=1
                findings.append({"topic":topic,"canonical_hash":digest(b),"code":issue["code"],"path":issue.get("path",[]),
                                 "claim_index":issue.get("claim_index"),"adjudication":"UNREVIEWED"})
        except (ValueError,TypeError,KeyError,AttributeError,ArithmeticError) as e:
            hits["AUDIT_EXCEPTION"]+=1;findings.append({"topic":topic,"code":"AUDIT_EXCEPTION","exception_type":type(e).__name__})
    # git ls-files also detects a sparse checkout accidentally omitting corpus content.
    tracked=set(subprocess.check_output(["git","-C",str(ROOT),"ls-files","-z","notes"],text=True).split("\0"))
    tracked={p for p in tracked if p.endswith("/content.json")}
    orphan=tracked-expected
    missing=[p for p in sorted(tracked) if not (ROOT/p).is_file()]
    counts["tracked_content_files"]=len(tracked);counts["orphan_content_files"]=len(orphan)
    counts["checkout_missing_content_files"]=len(missing)
    for p in sorted(orphan):findings.append({"code":"ORPHAN_CONTENT","path":p})
    for p in missing:findings.append({"code":"CHECKOUT_MISSING","path":p})
    return {"schema_version":1,"revision":subprocess.check_output(["git","-C",str(ROOT),"rev-parse","HEAD"],text=True).strip(),
            "counts":dict(counts),"rule_hits":dict(sorted(hits.items())),"findings":findings,
            "adjudicated_true_positives":None,"adjudicated_false_positives":None,
            "scope":"Canonical bilingual pairs and six same-language deck bodies. No publication mutation, proof, visual or independent model review."}

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
    result=audit()
    a.output.parent.mkdir(parents=True,exist_ok=True)
    a.output.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print("CORPUS_AUDIT "+json.dumps({k:v for k,v in result.items() if k!="findings"},ensure_ascii=False),flush=True)
    if result["counts"]["checkout_missing_content_files"]:raise SystemExit("incomplete checkout; cannot claim full corpus coverage")
if __name__=="__main__":main()
