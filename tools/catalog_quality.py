#!/usr/bin/env python3
"""Reproducible current-catalog completeness report (not mathematical certification)."""
from __future__ import annotations
import argparse
import json
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path
from catalog import load, group

def title_key(row):
    return row["stage"] + "/" + "".join(unicodedata.normalize("NFKC", row["title"]).split())

def inspect(rows):
    groups = defaultdict(list)
    for row in rows:
        groups[title_key(row)].append(row)
    duplicates = [{"key": key, "ids": sorted(r["id"] for r in records)}
                  for key, records in sorted(groups.items()) if len(records) > 1]
    missing = {
        "descriptions": sorted(r["id"] for r in rows if not (r["description"] or "").strip()),
        "formula_or_property_references": sorted(r["id"] for r in rows
            if not r["formulas"] or not all(x.strip() for x in r["formulas"])),
        "english_titles": sorted(r["id"] for r in rows if not (r["title_en"] or "").strip()),
        "related_terms": sorted(r["id"] for r in rows
            if not r["related_terms"] or not all(x.strip() for x in r["related_terms"])),
    }
    isolated = sorted(r["id"] for r in rows if not r["prerequisite_ids"] and not r["successor_ids"])
    return {
        "topics": len(rows),
        "unique_ids": len({r["id"] for r in rows}),
        "by_group": dict(sorted(Counter(group(r) for r in rows).items())),
        "by_domain": dict(sorted(Counter(r["domain"] for r in rows).items())),
        "formula_occurrences": sum(len(r["formulas"]) for r in rows),
        "prerequisite_edges": sum(len(r["prerequisite_ids"]) for r in rows),
        "isolated_prerequisite_nodes": isolated,
        "same_stage_title_groups": duplicates,
        "missing": missing,
        "independent_mathematical_review_complete": all(r["math_review_status"] == "reviewed" for r in rows),
        "scope": "Completeness and candidate triage only; an isolated node or repeated title is not automatically an error.",
    }

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    result = inspect(load())
    content = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(content, encoding="utf-8")
    else:
        print(content, end="")

if __name__ == "__main__":
    main()
