#!/usr/bin/env python3
"""Generate auditable curriculum crosswalk, formula triage and prerequisite graph.

This is a read-only projection of the canonical catalog. A risk flag is not a
mathematical verdict. Secondary TOC matches are not official edition alignment.
"""
from __future__ import annotations
import argparse
import hashlib
import json
import re
from collections import Counter, defaultdict, deque
from pathlib import Path
from catalog import ROOT, load, group, require

RULES = [
    ("division_domain", r"[/÷]|分母|倒数", "检查原分母、除式及约去因子是否非零", "例如 (x²−1)/(x+1) 在 x=−1 无定义"),
    ("root_domain", r"√|根式|平方根|立方根", "实偶次根被开方数非负；平方根取非负值；平方变形须验根", "例如 √((-2)²)=2 而不是−2"),
    ("log_domain", r"log|ln\b|lg\b|对数", "每个真数为正，底数正且不为1；检查换底与不等号方向", "例如 log₂((-2)(-2))有定义而 log₂(-2)无实数值"),
    ("power_domain", r"\^|指数幂|负指数", "区分整数幂、实指数、零底数及复数主值", "例如 ((−1)²)^(1/2)=1，不等于−1"),
    ("inequality", r"[<>≤≥]|不等式", "检查不等号方向、取等点、端点与可行域；标根法检查重数", "例如 −2×1>−2×2，乘负数不等号反向"),
    ("trig", r"sin|cos|tan|弧度|三角函数", "检查弧度、象限、周期、三角倒数的分母及反函数分支", "例如 tan(π/2)不存在"),
    ("calculus", r"∫|导数|微分|d[xy]/d[xt]|lim\b|极限", "检查可导/可积/连续条件、积分常数、间断点及常数解", "例如 |x| 在0不可导；分离变量可遗漏平衡解"),
    ("probability", r"P\(|概率|分布|伯努利|独立", "区分独立和互斥、正条件概率、同分布、样本空间及参数范围", "例如概率为0的事件不能作为通常条件概率的分母"),
    ("statistics", r"方差|均值|样本|置信|Σ|标准差|频率", "核对总体/样本定义、分母n或n−1、独立性及近似假设", "例如 n=1 时无偏样本方差公式无定义"),
    ("geometry", r"面积|体积|斜率|距离|周长|角|平行|垂直", "检查非退化、单位、对应关系、斜率存在性及特殊位置", "例如竖直线斜率不存在"),
    ("combinatorics", r"排列|组合|计数|n!|C\(", "检查整数指标、重复、顺序及限制；区分可重复选取", "例如 AAB 的无约束排列为3，首位必须B时仅1种"),
]

def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))

def curriculum(rows, data):
    books = {b["id"]: b for b in data["books"]}
    require(len(books) == len(data["books"]), "duplicate book IDs")
    compiled = []
    for rule in data["rules"]:
        b = books[rule["book_id"]]
        require(rule["chapter"] in {c["number"] for c in b["chapters"]}, "unknown chapter")
        compiled.append((re.compile(rule["id_pattern"]), rule))
    result = []
    matches = Counter()
    for r in rows:
        candidates = []
        for i, (pat, rule) in enumerate(compiled):
            if pat.search(r["id"]):
                matches[i] += 1
                b = books[rule["book_id"]]
                candidates.append({"book_id": b["id"], "chapter": rule["chapter"],
                    "reason": rule["reason"], "confidence": rule["confidence"],
                    "source_urls": b["source_urls"]})
        if candidates:
            status = "candidate_secondary_toc"
        elif r["kind"] == "curriculum" and r["stage"] == "primary" and r["grade"] == 6:
            status = "outside_shanghai_54_primary"
        elif r["kind"] == "a_level":
            status = "outside_shanghai_curriculum"
        elif r["kind"] == "curriculum":
            status = "legacy_only_pending_mapping"
        else:
            status = "no_direct_mapping_review_needed"
        result.append({"topic_id": r["id"], "title": r["title"], "kind": r["kind"],
            "legacy": {"stage": r["stage"], "grade": r["grade"], "term": r["term"],
                "chapter": r["chapter"], "unit": r["unit"]}, "status": status, "candidates": candidates})
    require(all(matches[i] for i in range(len(compiled))), "unmatched curriculum rule")
    return result

def formula_inventory(rows):
    result = []
    for r in rows:
        if not r["formulas"]:
            result.append({"topic_id": r["id"], "formula_id": None, "formula": None,
                "status": "no_formula_check_if_not_applicable", "checks": []})
            continue
        counts = Counter()
        for f in r["formulas"]:
            digest = hashlib.sha256(f.encode("utf-8")).hexdigest()[:20]
            counts[digest] += 1
            fid = f'{r["id"]}:{digest}:{counts[digest]}'
            checks = [{"rule": name, "question": question, "illustrative_boundary": example}
                for name, pattern, question, example in RULES if re.search(pattern, f, re.I)]
            result.append({"topic_id": r["id"], "formula_id": fid, "formula": f,
                "status": "pending_independent_review", "checks": checks or [
                    {"rule": "general", "question": "核对定义、适用条件、单位、符号和证明；概念性条目不强制公式",
                     "illustrative_boundary": None}]})
    return result

def graph(rows):
    nodes = {r["id"]: r for r in rows}
    incoming = {rid: len(r["prerequisite_ids"]) for rid, r in nodes.items()}
    outgoing = defaultdict(list)
    edges = []
    candidates = []
    related = set()
    for rid, r in nodes.items():
        for p in r["prerequisite_ids"]:
            require(p in nodes and rid in nodes[p]["successor_ids"], "nonreciprocal prerequisite")
            edges.append({"source": p, "target": rid, "kind": "prerequisite",
                          "target_dependency_status": r["dependency_status"]})
            outgoing[p].append(rid)
        for c in r["prerequisite_candidates"]:
            candidates.append({"source": c["id"], "target": rid, "kind": "candidate",
                               "reason": c["reason"]})
        for other in r["related_topic_ids"]:
            related.add(tuple(sorted((rid, other))))
    # Kahn's algorithm yields a reproducible order without treating candidates as edges.
    queue = deque(sorted(rid for rid, deg in incoming.items() if deg == 0))
    order = []
    level = dict.fromkeys(nodes, 0)
    while queue:
        rid = queue.popleft()
        order.append(rid)
        for child in sorted(outgoing[rid]):
            level[child] = max(level[child], level[rid] + 1)
            incoming[child] -= 1
            if incoming[child] == 0:
                queue.append(child)
    require(len(order) == len(nodes), "dependency cycle")
    isolated = [rid for rid, r in nodes.items() if not r["prerequisite_ids"] and not r["successor_ids"]]
    return {"direction": "prerequisite_to_topic",
        "nodes": [{"id": rid, "title": r["title"], "group": group(r), "domain": r["domain"],
                   "layer": level[rid], "dependency_status": r["dependency_status"]} for rid,r in nodes.items()],
        "edges": edges, "candidate_edges": candidates,
        "related_pairs": [list(pair) for pair in sorted(related)],
        "topological_order": order, "isolated_topic_ids": isolated}

def evidence(rows, root=ROOT):
    byid = {r["id"]:r for r in rows}
    directory = root/"data/research/p0-2026-12-03"
    reviews = []
    links = []
    for file in sorted(directory.glob("math-corrections*.json")):
        for e in read_json(file)["records"]:
            require(e["id"] in byid and e["conditions"] and e["counterexample"], "invalid formula evidence")
            # Historical records remain intact; flag, rather than erase, subsequent changes.
            reviews.append(dict(e, current_formula_match=e["after_formulas"] == byid[e["id"]]["formulas"]))
    for file in sorted(directory.glob("dependency-evidence*.json")):
        for e in read_json(file)["edges"]:
            require(e["prerequisite"] in byid and e["topic"] in byid and e["reason"], "invalid dependency evidence")
            links.append(dict(e, current_edge_present=e["prerequisite"] in byid[e["topic"]]["prerequisite_ids"]))
    return reviews, links

def write_json(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")

def write_jsonl(path, values):
    path.write_text("".join(json.dumps(v, ensure_ascii=False, separators=(",",":"))+"\n" for v in values), encoding="utf-8")

def run(output, rows=None):
    rows = load() if rows is None else rows
    data = read_json(ROOT/"data/curricula/shanghai-2026.json")
    mapping = curriculum(rows, data)
    formulas = formula_inventory(rows)
    g = graph(rows)
    reviews, links = evidence(rows)
    output.mkdir(parents=True, exist_ok=True)
    write_jsonl(output/"curriculum-crosswalk.jsonl", mapping)
    write_jsonl(output/"formula-review-queue.jsonl", formulas)
    write_json(output/"dependency-graph.json", g)
    write_json(output/"correction-evidence.json", reviews)
    write_json(output/"dependency-evidence.json", links)
    # Graphviz uses quoted, escaped strings; include all nodes and explicit edges only.
    dot = ["digraph prerequisites {", "  rankdir=LR;"]
    dot.extend("  "+json.dumps(n["id"])+" [label="+json.dumps(n["title"],ensure_ascii=False)+"];" for n in g["nodes"])
    dot.extend("  "+json.dumps(e["source"])+" -> "+json.dumps(e["target"])+";" for e in g["edges"])
    (output/"prerequisites.dot").write_text("\n".join(dot+["}"])+"\n",encoding="utf-8")
    summary = {"topics":len(rows), "book_slots":len(data["books"]),
      "books_with_secondary_toc":sum(bool(b["chapters"]) for b in data["books"]),
      "mapping_status":dict(Counter(x["status"] for x in mapping)),
      "formula_occurrences":sum(x["formula_id"] is not None for x in formulas),
      "topics_without_formula":sum(x["formula_id"] is None for x in formulas),
      "triage_flags":dict(Counter(c["rule"] for x in formulas for c in x["checks"])),
      "targeted_correction_records":len(reviews), "current_correction_records":sum(x["current_formula_match"] for x in reviews),
      "explicit_dependency_edges":len(g["edges"]), "candidate_edges":len(g["candidate_edges"]),
      "new_evidence_edges":len(links), "new_evidence_edges_present":sum(x["current_edge_present"] for x in links),
      "isolated_topics":len(g["isolated_topic_ids"]), "dag_layers":max((x["layer"] for x in g["nodes"]),default=0)+1,
      "independent_review_status":"pending; machine inventory and targeted corrections are not full mathematical approval"}
    write_json(output/"summary.json",summary)
    return summary

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output",type=Path,default=ROOT/"_p0_audit")
    args=parser.parse_args()
    print(json.dumps(run(args.output),ensure_ascii=False,indent=2))
