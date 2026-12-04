#!/usr/bin/env python3
"""Collect measured statistics for the 17 VISUAL_SKIPPED (gate-passed) primary topics.

Read-only over notes/** and scripts/state/**. Writes metrics.json next to this file.

Usage: python3 data/research/2026-12-04/passed-17/collect_metrics.py
"""

from __future__ import annotations

import glob
import json
import os
import re
import statistics
from collections import Counter, defaultdict

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "metrics.json")

TOPICS = [
    "PRI-G01-S2-C06-002",
    "PRI-G01-S2-C07-001",
    "PRI-G02-S1-C02-003",
    "PRI-G02-S1-C02-004",
    "PRI-G02-S1-C03-001",
    "PRI-G02-S1-C03-002",
    "PRI-G02-S1-C05-002",
    "PRI-G02-S1-C06-001",
    "PRI-G02-S2-C01-001",
    "PRI-G02-S2-C02-001",
    "PRI-G02-S2-C02-002",
    "PRI-G02-S2-C03-003",
    "PRI-G02-S2-C04-001",
    "PRI-G02-S2-C04-002",
    "PRI-G02-S2-C05-001",
    "PRI-G02-S2-C05-003",
    "PRI-G02-S2-C06-002",
]

LANG_DIRS = ["zh-CN", "en"]
PLATFORMS = ["xiaohongshu", "douyin", "wechat"]

# Strings that render as visible Latin text but are NOT prose language. Used to
# decide whether a text node is Chinese or English for the bilingual comparison.
CJK = re.compile(r"[\u4e00-\u9fff]")


def note_root(topic: str) -> str:
    hits = glob.glob(os.path.join(REPO, "notes", "*", "*", "*", topic))
    assert len(hits) == 1, (topic, hits)
    return hits[0]


def variant_dirs(topic: str):
    root = note_root(topic)
    for lang in LANG_DIRS:
        for plat in PLATFORMS:
            d = os.path.join(root, lang, plat)
            if os.path.isdir(d):
                yield lang, plat, d


def texts_of_card(card):
    """Yield (field, text) for every author-visible prose field of a card."""
    for key in ("title", "eyebrow", "lead", "takeaway", "cue", "caption"):
        v = card.get(key)
        if isinstance(v, str) and v.strip():
            yield key, v
    for b in card.get("blocks") or []:
        if isinstance(b.get("title"), str):
            yield "block.title", b["title"]
        if isinstance(b.get("text"), str):
            yield "block.text", b["text"]


def norm_len(s: str) -> int:
    """Character count ignoring whitespace, so zh/en are comparable in spirit."""
    return len(re.sub(r"\s+", "", s))


def scene_summary(scene):
    objs = scene.get("objects") or []
    kinds = Counter(o.get("kind") for o in objs)
    labels = [o for o in objs if o.get("kind") == "point"]
    labelled = [o for o in labels if o.get("label") is not False]
    return {
        "bounds": scene.get("bounds"),
        "objectCount": len(objs),
        "kinds": dict(sorted(kinds.items())),
        "pointCount": len(labels),
        "pointsLabelTrue": len(labelled),
        "objectIds": [o.get("id") for o in objs],
        "styles": dict(Counter(o.get("style") for o in objs if o.get("style"))),
        "hasAxes": bool(scene.get("axes", False)),
    }


def dist(values):
    if not values:
        return None
    vs = sorted(values)
    return {
        "n": len(vs),
        "min": vs[0],
        "p25": vs[int(0.25 * (len(vs) - 1))],
        "median": statistics.median(vs),
        "p75": vs[int(0.75 * (len(vs) - 1))],
        "max": vs[-1],
        "mean": round(statistics.fmean(vs), 1),
    }


def main():
    variants = []
    legacy_figures = Counter()
    spec_kinds = Counter()
    figure_topics = set()
    for topic in TOPICS:
        for lang, plat, d in variant_dirs(topic):
            cpath = os.path.join(d, "content.json")
            mpath = os.path.join(d, "png", "manifest.json")
            if not os.path.exists(cpath):
                continue
            content = json.load(open(cpath, encoding="utf-8"))
            manifest = json.load(open(mpath, encoding="utf-8")) if os.path.exists(mpath) else None
            pages = manifest["pages"] if manifest else []
            rows = []
            for i, card in enumerate(content["cards"]):
                row = {
                    "page": i + 1,
                    "layout": card.get("layout"),
                    "purpose": card.get("purpose"),
                    "hasFigureScene": "figure_scene" in card,
                    "hasFigureSpec": "figure_spec" in card,
                    "hasFormula": "formula" in card,
                    "blockCount": len(card.get("blocks") or []),
                    "blockTones": [b.get("tone") for b in card.get("blocks") or []],
                    "blockRoles": [b.get("role") for b in card.get("blocks") or []],
                    "hasLead": "lead" in card,
                    "hasCue": "cue" in card,
                    "hasTakeaway": "takeaway" in card,
                    "questionId": card.get("question_id"),
                    "answerTo": card.get("answer_to"),
                    "titleLen": norm_len(card.get("title") or ""),
                    "leadLen": norm_len(card.get("lead") or "") if "lead" in card else None,
                    "takeawayLen": norm_len(card.get("takeaway") or "") if "takeaway" in card else None,
                    "cueLen": norm_len(card.get("cue") or "") if "cue" in card else None,
                    "blockTitleLens": [norm_len(b.get("title") or "") for b in card.get("blocks") or []],
                    "blockTextLens": [norm_len(b.get("text") or "") for b in card.get("blocks") or []],
                }
                if i < len(pages):
                    p = pages[i]
                    row["manifest"] = {
                        "layout": p.get("layout"),
                        "purpose": p.get("purpose"),
                        "headlinePx180": p.get("headlinePx180"),
                        "headlineLines": p.get("headlineLines"),
                        "phoneBodyMin": p.get("phoneBodyMin"),
                        "maxGap": p.get("maxGap"),
                        "warnings": p.get("warnings"),
                        "errors": p.get("errors"),
                    }
                if "figure" in card:
                    legacy_figures[card["figure"]] += 1
                    figure_topics.add((topic, "legacy:" + card["figure"]))
                if "figure_spec" in card:
                    spec_kinds[card["figure_spec"].get("kind")] += 1
                    figure_topics.add((topic, "spec:" + str(card["figure_spec"].get("kind"))))
                if "figure_scene" in card:
                    row["scene"] = scene_summary(card["figure_scene"])
                    figure_topics.add((topic, "figure_scene"))
                rows.append(row)
            variants.append(
                {
                    "topic": topic,
                    "language": lang,
                    "platform": plat,
                    "noteDir": os.path.relpath(d, REPO),
                    "cardCount": len(content["cards"]),
                    "theme": content.get("theme"),
                    "mode": content.get("mode"),
                    "contentType": content.get("content_type"),
                    "stage": content.get("stage"),
                    "goal": content.get("goal"),
                    "title": content.get("title"),
                    "series": content.get("series"),
                    "manifestStatus": manifest.get("status") if manifest else None,
                    "pngCount": len(manifest.get("files", [])) if manifest else None,
                    "cards": rows,
                }
            )

    # ---------------- aggregates ----------------
    by_layout = defaultdict(list)
    for v in variants:
        for c in v["cards"]:
            by_layout[c["layout"]].append((v, c))

    def layout_block(title, key):
        out = {}
        for layout, items in sorted(by_layout.items()):
            vals = []
            for v, c in items:
                vals.extend(c[key])
            out[layout] = dist(vals)
        return out

    # per-card text volume per layout
    per_layout_title = {}
    per_layout_block_title = {}
    per_layout_block_text = {}
    per_layout_block_total = {}
    per_layout_lead = {}
    per_layout_takeaway = {}
    for layout, items in sorted(by_layout.items()):
        per_layout_title[layout] = dist([c["titleLen"] for _, c in items])
        per_layout_block_title[layout] = dist([x for _, c in items for x in c["blockTitleLens"]])
        per_layout_block_text[layout] = dist([x for _, c in items for x in c["blockTextLens"]])
        per_layout_block_total[layout] = dist(
            [sum(c["blockTextLens"]) for _, c in items if c["blockTextLens"]]
        )
        per_layout_lead[layout] = dist([c["leadLen"] for _, c in items if c["leadLen"]])
        per_layout_takeaway[layout] = dist([c["takeawayLen"] for _, c in items if c["takeawayLen"]])

    # headline lines by layout & by title length bucket
    hlines = defaultdict(Counter)
    for v in variants:
        for c in v["cards"]:
            m = c.get("manifest")
            if m:
                hlines[c["layout"]][m["headlineLines"]] += 1

    # warnings
    warn_counter = Counter()
    err_counter = Counter()
    for v in variants:
        for c in v["cards"]:
            m = c.get("manifest") or {}
            for w in m.get("warnings") or []:
                warn_counter[(c["layout"], w)] += 1
            for e in m.get("errors") or []:
                err_counter[(c["layout"], e)] += 1

    # headlinePx180 / phoneBodyMin by layout+language
    px = defaultdict(list)
    for v in variants:
        for c in v["cards"]:
            m = c.get("manifest")
            if m:
                px[(c["layout"], v["language"], "headlinePx180")].append(m["headlinePx180"])
                px[(c["layout"], v["language"], "phoneBodyMin")].append(m["phoneBodyMin"])
    hpx = {}
    for layout in sorted(by_layout):
        for lang in LANG_DIRS:
            head = dist(px.get((layout, lang, "headlinePx180"), []))
            body = dist(px.get((layout, lang, "phoneBodyMin"), []))
            if head or body:
                hpx[f"{layout}|{lang}"] = {"headlinePx180": head, "phoneBodyMin": body}

    # maxGap by layout (cover is qualitatively different)
    gaps = {}
    for layout in sorted(by_layout):
        gaps[layout] = dist([c["manifest"]["maxGap"] for _, c in by_layout[layout] if c.get("manifest")])

    # layout sequences
    sequences = Counter()
    for v in variants:
        sequences[" > ".join(c["layout"] for c in v["cards"])] += 1
    purpose_sequences = Counter()
    for v in variants:
        purpose_sequences[" > ".join(str(c["purpose"]) for c in v["cards"])] += 1

    # layout -> purpose mapping
    layout_purpose = defaultdict(Counter)
    for v in variants:
        for c in v["cards"]:
            layout_purpose[c["layout"]][c["purpose"]] += 1

    # blockCount by layout
    block_count = {}
    for layout, items in sorted(by_layout.items()):
        block_count[layout] = dist([c["blockCount"] for _, c in items])
        block_count[layout]["histogram"] = dict(sorted(Counter(c["blockCount"] for _, c in items).items()))

    # block titles used, by layout
    block_title_vocab = defaultdict(Counter)
    block_tone_hist = Counter()
    block_role_hist = Counter()
    for v in variants:
        for c in v["cards"]:
            for t in c["blockTitleLens"]:
                pass
            for tone in c["blockTones"]:
                block_tone_hist[tone] += 1
            for role in c["blockRoles"]:
                block_role_hist[role] += 1
    # actual block title strings
    block_title_strings = defaultdict(Counter)
    for v in variants:
        if v["language"] != "zh-CN" or v["platform"] != "xiaohongshu":
            continue
        d = os.path.join(REPO, v["noteDir"])
        content = json.load(open(os.path.join(d, "content.json"), encoding="utf-8"))
        for card in content["cards"]:
            for b in card.get("blocks") or []:
                block_title_strings[card.get("layout")][b.get("title")] += 1

    # cue vocabulary
    cues = defaultdict(Counter)
    for v in variants:
        if v["platform"] != "xiaohongshu":
            continue
        content = json.load(open(os.path.join(REPO, v["noteDir"], "content.json"), encoding="utf-8"))
        for card in content["cards"]:
            if card.get("cue"):
                cues[v["language"]][(card.get("layout"), card["cue"])] += 1

    # figure usage
    fig_scene_cards = sum(1 for v in variants for c in v["cards"] if c["hasFigureScene"])
    fig_spec_cards = sum(1 for v in variants for c in v["cards"] if c["hasFigureSpec"])
    total_cards = sum(len(v["cards"]) for v in variants)
    scene_kinds = Counter()
    scene_label_policy = Counter()
    scene_bounds = Counter()
    scene_by_layout = Counter()
    for v in variants:
        for c in v["cards"]:
            if "scene" in c:
                s = c["scene"]
                scene_by_layout[c["layout"]] += 1
                for k, n in s["kinds"].items():
                    scene_kinds[k] += n
                scene_bounds[tuple(s["bounds"])] += 1
                scene_label_policy[
                    ("all-false" if s["pointsLabelTrue"] == 0 else "some-true")
                ] += 1

    # bilingual pairing: zh vs en of the same topic/platform
    bifacts = []
    for topic in TOPICS:
        zh = next((v for v in variants if v["topic"] == topic and v["language"] == "zh-CN" and v["platform"] == "xiaohongshu"), None)
        en = next((v for v in variants if v["topic"] == topic and v["language"] == "en" and v["platform"] == "xiaohongshu"), None)
        if not zh or not en:
            continue
        bifacts.append(
            {
                "topic": topic,
                "zhTitle": zh["title"],
                "enTitle": en["title"],
                "zhSeries": zh["series"],
                "enSeries": en["series"],
                "zhGoal": zh["goal"],
                "enGoal": en["goal"],
                "zhCards": zh["cardCount"],
                "enCards": en["cardCount"],
                "sameLayoutSequence": [c["layout"] for c in zh["cards"]] == [c["layout"] for c in en["cards"]],
                "zhTitleLens": [c["titleLen"] for c in zh["cards"]],
                "enTitleLens": [c["titleLen"] for c in en["cards"]],
                "zhBlockTextTotal": sum(sum(c["blockTextLens"]) for c in zh["cards"]),
                "enBlockTextTotal": sum(sum(c["blockTextLens"]) for c in en["cards"]),
            }
        )

    metrics = {
        "generatedBy": "data/research/2026-12-04/passed-17/collect_metrics.py",
        "sample": {
            "topics": len(TOPICS),
            "variants": len(variants),
            "cards": total_cards,
            "pngManifests": len([v for v in variants if v["manifestStatus"]]),
            "manifestStatuses": dict(Counter(v["manifestStatus"] for v in variants)),
            "languages": dict(Counter(v["language"] for v in variants)),
            "platforms": dict(Counter(v["platform"] for v in variants)),
            "themes": dict(Counter(v["theme"] for v in variants)),
            "modes": dict(Counter(v["mode"] for v in variants)),
            "contentTypes": dict(Counter(v["contentType"] for v in variants)),
        },
        "structure": {
            "cardsPerTopicZhXhs": {
                v["topic"]: v["cardCount"]
                for v in variants
                if v["language"] == "zh-CN" and v["platform"] == "xiaohongshu"
            },
            "cardCountDist": dist([v["cardCount"] for v in variants]),
            "layoutSequences": sequences.most_common(),
            "purposeSequences": purpose_sequences.most_common(),
            "layoutPurpose": {k: dict(v) for k, v in sorted(layout_purpose.items())},
            "blockCountByLayout": block_count,
            "headlineLinesByLayout": {k: dict(v) for k, v in hlines.items()},
        },
        "capacity": {
            "titleCharsByLayout": per_layout_title,
            "blockTitleCharsByLayout": per_layout_block_title,
            "blockTextCharsByLayout": per_layout_block_text,
            "blockTextTotalCharsByLayout": per_layout_block_total,
            "leadCharsByLayout": per_layout_lead,
            "takeawayCharsByLayout": per_layout_takeaway,
            "pxByLayoutLanguage": hpx,
            "maxGapByLayout": gaps,
        },
        "figures": {
            "cardsWithFigureScene": fig_scene_cards,
            "cardsWithFigureSpec": fig_spec_cards,
            "cardsWithLegacyFigure": sum(legacy_figures.values()),
            "cardsWithAnyFigure": fig_scene_cards + fig_spec_cards + sum(legacy_figures.values()),
            "legacyFigurePresets": dict(legacy_figures),
            "figureSpecKinds": dict(spec_kinds),
            "topicsWithFigures": sorted({t for t, _ in figure_topics}),
            "figureUsage": sorted(f"{t} :: {k}" for t, k in figure_topics),
            "figureOnPracticePages": sum(
                1 for v in variants for c in v["cards"]
                if c["purpose"] == "practice" and (c["hasFigureScene"] or c["hasFigureSpec"])
            ),
            "cardsTotal": total_cards,
            "sceneKinds": dict(scene_kinds.most_common()),
            "sceneByLayout": dict(scene_by_layout),
            "boundsFrequency": {str(k): v for k, v in scene_bounds.most_common()},
            "labelPolicy": dict(scene_label_policy),
        },
        "bilingual": bifacts,
        "diagnostics": {
            "warnings": {f"{k[0]} :: {k[1]}": v for k, v in warn_counter.most_common()},
            "errors": {f"{k[0]} :: {k[1]}": v for k, v in err_counter.most_common()},
            "blockTones": dict(block_tone_hist),
            "blockRoles": dict(block_role_hist),
        },
        "blockTitleVocabZh": {k: dict(v) for k, v in block_title_strings.items()},
        "cueVocab": {k: [f"{a} :: {b}" for (a, b), n in v.most_common()] for k, v in cues.items()},
        "variants": variants,
    }

    # Merge the rendered measurement produced by measure_capacity.py (run it first).
    cap_path = os.path.join(os.path.dirname(__file__), "capacity.json")
    if os.path.exists(cap_path):
        cap = json.load(open(cap_path, encoding="utf-8"))
        metrics["renderedCapacity"] = {
            "source": "capacity.json (headless Chromium 1080x1440, read-only file:// load)",
            "slackPxAllCards": cap["slackAllPx"],
            "byLayout": {
                layout: {
                    "cards": s["cards"],
                    "slackPx": s["slackPx"],
                    "slackBodyLines": s["slackBodyLines"],
                    "headlineLines": s["headlineLines"],
                    "bodyLinesPerCard": s["bodyLinesPerCard"],
                }
                for layout, s in cap["byLayout"].items()
            },
            "figureHeightPx": sorted(
                {
                    (r["layout"], r["figureHeight"])
                    for r in cap["cards"]
                    if r.get("figureHeight")
                }
            ),
            "tightestCards": cap["tightestCards"],
        }
    else:
        metrics["renderedCapacity"] = None

    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(metrics, f, ensure_ascii=False, indent=1)
    print("wrote", OUT)
    print("variants", len(variants), "cards", total_cards)
    print("layouts", {k: len(v) for k, v in sorted(by_layout.items())})


if __name__ == "__main__":
    main()
