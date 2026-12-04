#!/usr/bin/env python3
"""Measure real rendered line counts and spare vertical space for the 17 gate-passed topics.

Read-only: loads each note.html in headless Chromium (file:// URL, no writes to the repo).
Writes capacity.json next to this file.

Metric definitions
------------------
avail      content box inner height (1080x1440 card minus header/footer and padding)
intrinsic  height the content actually needs = sum of direct children intrinsic heights
           + declared CSS row-gap between them. For .blocks (flex:1, stretched) we use the
           sum of .block heights + row gaps, or the taller column when the grid is 2-column.
slack      avail - intrinsic. Auto margins (e.g. cover takeaway margin-top:auto) show up
           here as spare space, which is exactly what they are. slack/lh tells how many
           more body lines the card could absorb.
lines      rendered line count per text element = height / line-height

Usage: python3 data/research/2026-12-04/passed-17/measure_capacity.py
"""

from __future__ import annotations

import glob
import json
import os
import statistics
from collections import Counter, defaultdict

from playwright.sync_api import sync_playwright

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "capacity.json")

TOPICS = [
    "PRI-G01-S2-C06-002", "PRI-G01-S2-C07-001", "PRI-G02-S1-C02-003", "PRI-G02-S1-C02-004",
    "PRI-G02-S1-C03-001", "PRI-G02-S1-C03-002", "PRI-G02-S1-C05-002", "PRI-G02-S1-C06-001",
    "PRI-G02-S2-C01-001", "PRI-G02-S2-C02-001", "PRI-G02-S2-C02-002", "PRI-G02-S2-C03-003",
    "PRI-G02-S2-C04-001", "PRI-G02-S2-C04-002", "PRI-G02-S2-C05-001", "PRI-G02-S2-C05-003",
    "PRI-G02-S2-C06-002",
]
LANGS = ["zh-CN", "en"]
PLATS = ["xiaohongshu", "douyin", "wechat"]

JS = r"""() => [...document.querySelectorAll('.card')].map(c => {
  const content = c.querySelector('.content');
  const cs = getComputedStyle(content);
  const box = content.getBoundingClientRect();
  const avail = box.height - parseFloat(cs.paddingTop) - parseFloat(cs.paddingBottom);
  const kids = [...content.children].filter(e => getComputedStyle(e).display !== 'none');
  const gap = (parseFloat(cs.rowGap) || 0);
  let intrinsic = 0;
  kids.forEach((e, i) => {
    if (e.classList.contains('blocks')) {
      // .blocks is flex:1 in non-cover layouts: measure its content, not its box.
      const bs = [...e.children].filter(x => getComputedStyle(x).display !== 'none');
      const bcs = getComputedStyle(e);
      const rowGap = parseFloat(bcs.rowGap) || 0;
      const colGap = parseFloat(bcs.columnGap) || 0;
      const multiCol = bcs.gridTemplateColumns.trim().split(/\s+/).length > 1;
      if (multiCol && bs.length > 1) {
        // two-column grid: height of one column dominates
        const half = Math.ceil(bs.length / 2);
        const colA = bs.slice(0, half).reduce((s, x) => s + x.getBoundingClientRect().height, 0) + rowGap * (half - 1);
        const colB = bs.slice(half).reduce((s, x) => s + x.getBoundingClientRect().height, 0) + rowGap * (Math.max(bs.length - half - 1, 0));
        intrinsic += Math.max(colA, colB) + colGap * 0;
      } else {
        intrinsic += bs.reduce((s, x) => s + x.getBoundingClientRect().height, 0) + rowGap * Math.max(bs.length - 1, 0);
      }
    } else {
      intrinsic += e.getBoundingClientRect().height;
    }
  });
  if (kids.length > 1) intrinsic += gap * (kids.length - 1);
  const fig = c.querySelector('.figure');
  const svg = c.querySelector('.figure svg');
  const texts = [...c.querySelectorAll('h1, h2, .lead, p, .takeaway, .eyebrow, figcaption')].map(e => {
    const st = getComputedStyle(e);
    const r = e.getBoundingClientRect();
    const lh = parseFloat(st.lineHeight);
    return {
      cls: e.tagName.toLowerCase() + (e.className ? '.' + String(e.className).split(' ').join('.') : ''),
      fs: parseFloat(st.fontSize),
      lh,
      width: Math.round(r.width),
      height: Math.round(r.height),
      lines: +(r.height / lh).toFixed(2),
      chars: [...e.textContent.replace(/\s+/g, '')].length,
      text: e.textContent.slice(0, 40),
    };
  });
  const h1 = c.querySelector('h1');
  return {
    figureHeight: fig ? Math.round(fig.getBoundingClientRect().height) : null,
    svgHeight: svg ? Math.round(svg.getBoundingClientRect().height) : null,
    layout: c.dataset.layout,
    purpose: c.dataset.purpose,
    language: c.dataset.language,
    avail: Math.round(avail),
    intrinsic: Math.round(intrinsic),
    slack: Math.round(avail - intrinsic),
    texts,
    headlineLines: +(h1.getBoundingClientRect().height / parseFloat(getComputedStyle(h1).lineHeight)).toFixed(2),
  };
})"""


def main():
    rows = []
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 1080, "height": 1440})
        for topic in TOPICS:
            root = glob.glob(os.path.join(REPO, "notes", "*", "*", "*", topic))[0]
            for lang in LANGS:
                for plat in PLATS:
                    path = os.path.join(root, lang, plat, "note.html")
                    if not os.path.exists(path):
                        continue
                    page.goto("file://" + path)
                    cards = page.evaluate(JS)
                    for i, card in enumerate(cards):
                        card.update({"topic": topic, "language": lang, "platform": plat, "page": i + 1})
                        rows.append(card)
        browser.close()

    by_layout = defaultdict(list)
    for r in rows:
        by_layout[r["layout"]].append(r)

    def dist(vs):
        if not vs:
            return None
        s = sorted(vs)
        n = len(s)
        return {
            "n": n,
            "min": s[0],
            "p25": s[int(0.25 * (n - 1))],
            "median": statistics.median(s),
            "p75": s[int(0.75 * (n - 1))],
            "max": s[-1],
        }

    summary = {}
    for layout, items in sorted(by_layout.items()):
        # body lines per card, and headroom expressed in body lines
        body_lines = []
        slack_by_lang = defaultdict(list)
        for r in items:
            bl = [t["lines"] for t in r["texts"] if t["cls"].startswith("p") or t["cls"] == "div.takeaway"]
            body_lines.append(sum(bl))
            # assume one body line = the tallest body line-height on that card
            lh = max([t["lh"] for t in r["texts"] if t["cls"].startswith("p") or t["cls"] == "div.takeaway"] or [68.16])
            slack_by_lang[r["language"]].append(r["slack"] / lh)
        summary[layout] = {
            "cards": len(items),
            "avail": dist([r["avail"] for r in items]),
            "slackPx": dist([r["slack"] for r in items]),
            "slackBodyLines": {k: dist(v) for k, v in sorted(slack_by_lang.items())},
            "headlineLines": dist([r["headlineLines"] for r in items]),
            "bodyLinesPerCard": dist(body_lines),
            "maxElementLines": {},
        }
        # max lines / max chars observed for each text class
        per_class = defaultdict(lambda: {"lines": [], "chars": []})
        for r in items:
            for t in r["texts"]:
                per_class[(r["language"], t["cls"])]["lines"].append(t["lines"])
                per_class[(r["language"], t["cls"])]["chars"].append(t["chars"])
        summary[layout]["maxElementLines"] = {
            f"{cls}|{lang}": {
                "lines": dist(v["lines"]),
                "chars": dist(v["chars"]),
                "maxChars": max(v["chars"]),
                "linesAtMaxChars": v["lines"][v["chars"].index(max(v["chars"]))],
            }
            for (lang, cls), v in sorted(per_class.items())
        }

    # global: tightest cards (smallest slack) = closest to the gate
    tightest = sorted(rows, key=lambda r: r["slack"])[:15]

    out = {
        "generatedBy": "data/research/2026-12-04/passed-17/measure_capacity.py",
        "engine": "headless Chromium 1080x1440 via Playwright; repo files loaded read-only",
        "sample": {"cards": len(rows), "topics": len(TOPICS), "layouts": dict(Counter(r["layout"] for r in rows))},
        "slackAllPx": dist([r["slack"] for r in rows]),
        "byLayout": summary,
        "tightestCards": [
            {
                "topic": r["topic"], "language": r["language"], "page": r["page"],
                "layout": r["layout"], "purpose": r["purpose"], "slack": r["slack"],
                "avail": r["avail"], "intrinsic": r["intrinsic"],
                "chars": [t["chars"] for t in r["texts"]],
            }
            for r in tightest
        ],
        "cards": rows,
    }
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print("wrote", OUT, "cards", len(rows))
    print("slack px", dist([r["slack"] for r in rows]))
    for layout, s in summary.items():
        print(layout, "slack", s["slackPx"], "slackLines", {k: v["min"] for k, v in s["slackBodyLines"].items()})


if __name__ == "__main__":
    main()
