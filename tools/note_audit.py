"""Audit existing reading editions in Chromium. Default is read-only."""
import argparse
import base64
from collections import Counter, defaultdict
import hashlib
import html
import json
from pathlib import Path
import random
import re
import sys

from catalog import ROOT, load, note_dir
from note_queue import CONTENT

SKILL = ROOT / ".pi/skills/math-note-design"
sys.path.insert(0, str(SKILL / "scripts"))
from audit import AUDIT_JS
from build import build

IMAGE = re.compile(r'src="((?:png|figures)/fig-[0-9]{2}\.png)"')
ARTICLE = re.compile(r'<article class="card [^>]*>')
# Scoped to legacy, hand-edited HTML. Never change the Skill template.
CSS = """
.card .figure img{align-self:center;max-width:100%;object-fit:contain;flex:none}
.card[data-fit] .content{gap:16px!important}
.card[data-fit] .blocks{gap:14px!important}
.card[data-fit] .blocks .block{padding-block:10px!important;gap:6px!important}
.card[data-fit] .figure{gap:10px!important}
.card[data-fit] .figure img{max-height:240px}

.card[data-fit="2"] .content{gap:12px!important;padding-bottom:20px!important}
.card[data-fit="2"] .blocks{gap:10px!important}
.card[data-fit="2"] :is(p,.takeaway){line-height:1.32!important}
.card[data-fit="2"] .formula{padding-block:10px!important}
.card[data-fit="2"] .figure img{max-height:200px}
"""
DENSE = """
.card[data-fit="3"] .content{gap:12px!important;padding-block:22px!important}
.card[data-fit="3"] .blocks{gap:10px!important}
.card[data-fit="3"] .blocks .block{padding-block:8px!important;gap:6px!important}
.card[data-fit="3"] .formula{padding-block:8px!important}
.card[data-fit="3"] .figure{gap:8px!important}
.card[data-fit="3"] .figure img{max-height:200px}
.card[data-fit="3"] .figure svg{max-height:394px}
.card[data-fit="3"] :is(p,.takeaway){font-size:46px!important;line-height:1.32!important}
.card[data-fit="3"][data-stage="primary"] :is(p,.takeaway){font-size:48px!important}
.card[data-fit="3"] figcaption{font-size:36px!important;line-height:1.28!important}
.card.layout-cover[data-fit="3"] h1{font-size:110px!important;line-height:1.12!important}
.card.layout-cover[data-fit="3"] .eyebrow{font-size:36px}
"""
TIGHT = """
.card[data-fit="4"] .content{gap:10px!important;padding-block:18px!important}
.card[data-fit="4"] .blocks{gap:8px!important}
.card[data-fit="4"] .blocks .block{padding-block:6px!important;gap:4px!important}
.card[data-fit="4"] .formula{padding-block:6px!important}
.card[data-fit="4"] .figure{gap:8px!important}
.card[data-fit="4"] .figure img{max-height:180px}
.card[data-fit="4"] .figure svg{max-height:380px!important}
.card[data-fit="4"] :is(p,.takeaway){font-size:46px!important;line-height:1.28!important}
.card[data-fit="4"][data-stage="primary"] :is(p,.takeaway){font-size:48px!important}
.card[data-fit="4"] .takeaway{padding-block:8px!important}
.card[data-fit="4"] figcaption{font-size:36px!important;line-height:1.25!important}
.card[data-fit="4"] h2{font-size:44px;line-height:1.24}
.card.layout-cover[data-fit="4"] h1{font-size:108px!important;line-height:1.1!important}
.card.layout-cover[data-fit="4"] .eyebrow{font-size:36px;line-height:1.25}
"""
CHECK = """() => {
 const rows = (""" + AUDIT_JS + """)();
 document.querySelectorAll('.card').forEach((card,i)=>{
  const row=rows[i];
  const box=e=>e.getBoundingClientRect();
  for(const f of card.querySelectorAll('figure')){
   const b=box(f);
   for(const e of f.children){
    const q=box(e);
    if(e.tagName==='IMG' && !e.naturalWidth)row.errors.push('missing image');
    if(q.top<b.top-2||q.bottom>b.bottom+2||q.left<b.left-2||q.right>b.right+2)
     row.errors.push('figure child overflow: '+e.tagName);
   }
  }
  for(const e of card.querySelectorAll('.blocks')){
   const a=box(e);
   for(const child of e.children){
    const r=box(child);
    if(r.bottom>a.bottom+2 || r.top<a.top-2)row.errors.push('block outside grid');
   }
  }
 });
 return rows;
}"""


def sample(paths, seed):
    groups = defaultdict(list)
    for p in sorted(paths):
        if p.parts[-3:-1] == ("zh-CN", "xiaohongshu"):
            groups[p.parts[-7:-5]].append(p)
    rng = random.Random(seed)
    return [p for k in sorted(groups) for p in rng.sample(groups[k], min(3, len(groups[k])))]


def inline_images(path, text):
    def embed(match):
        image = path.parent / match[1]
        if image.is_symlink() or image.parent.is_symlink():
            raise ValueError(image)
        return 'src="data:image/png;base64,' + base64.b64encode(image.read_bytes()).decode() + '"'
    return IMAGE.sub(embed, text)


def measure(page, text):
    page.set_content('<!doctype html><meta http-equiv="Content-Security-Policy" content="default-src \'none\'; '
                     'style-src \'unsafe-inline\'; img-src data:">' + text, wait_until="load")
    page.evaluate("document.fonts.ready")
    rows = page.evaluate(CHECK)
    if not rows:
        raise ValueError("no cards")
    return rows


def failures(rows):
    return {r["page"]: r["errors"] for r in rows if r["errors"]}


def styled(text, levels):
    numbers = iter(range(1, 100))
    def mark(m):
        level = levels.get(next(numbers))
        return m[0][:-1] + f' data-fit="{level}">' if level else m[0]
    css = CSS + (DENSE if 3 in levels.values() else "")
    if 4 in levels.values():
        css += TIGHT
    return ARTICLE.sub(mark, text).replace("</head>", '<style id="reading-fit">' + css + "</style></head>", 1)


def repair(page, text, rows):
    levels = {}
    for level in (1, 2, 3, 4):
        trial = {**levels, **{n: level for n in failures(rows) if n not in levels}}
        if trial == levels:
            break
        checked = measure(page, styled(text, trial))
        levels.update({n: level for n in trial if n not in levels and n not in failures(checked)})
    return levels


def separate_figures(path, text):
    """Keep the export directory exclusive to manifest cards."""
    png = path.parent / "png"
    images = {p for p in png.glob("fig-*.png")}
    expected = {path.parent / name for name in IMAGE.findall(text) if name.startswith("png/")}
    if images != expected:
        raise ValueError(f"unexpected or missing figure in {path}")
    if not images:
        return text
    dest = path.parent / "figures"
    dest.mkdir(exist_ok=False)
    for image in sorted(images):
        image.rename(dest / image.name)
    return text.replace('src="png/fig-', 'src="figures/fig-')


def editorial_checks(text):
    """Page numbers for human review. No semantic rewrites from these signals."""
    issues = defaultdict(list)
    chunks = ARTICLE.split(text)[1:]
    purposes = re.findall(r'data-purpose="([^"]+)"', text)
    for i, card in enumerate(chunks, 1):
        match = CONTENT.search(card)
        body = match[1] if match else ""
        prose = re.sub(r"<(math|svg)\b.*?</\1>", " ", body, flags=re.S)
        visible = html.unescape(re.sub(r"<[^>]+>", " ", prose))
        leads = re.findall(r'<p class="lead"[^>]*>(.*?)</p>', body, re.S)
        # A prior translator split |x-a| and √(a²)=|a| at each vertical bar.
        if any(not x.strip() or x.strip() in (".", "。") for x in leads) or len(leads) > 3:
            issues["fragmented_lead"].append(i)
        if re.search(r"[A-Za-z][_^][A-Za-z0-9({]", visible):
            issues["plain_scripts"].append(i)
        if i == 1 and not re.search(r"<(?:figure|math|section)\b", body):
            issues["text_only_cover"].append(i)
        if i <= len(purposes) and purposes[i-1] == "practice" and purposes[i:i+1] != ["answer"]:
            issues["feedback_order"].append(i)
        if re.search(r"\b(?:TODO|FIXME|NaN)\b|待补充|占位符", visible):
            issues["placeholder"].append(i)
        if any(not re.search(r' alt="[^"]+"', tag) for tag in re.findall(r"<img\b[^>]+>", body)):
            issues["missing_alt"].append(i)
    return dict(issues)


def improve_labels(page, path, text, rows):
    """Enlarge small scene labels only when a fresh audit adds no collision or overflow."""
    if 'id="reading-labels"' in text:
        return text, rows
    selected = [r["page"] for r in rows if any(w.startswith("SVG label below") for w in r["warnings"])]
    if not selected:
        return text, rows
    selectors = [f'.deck>.card:nth-child({n}) svg text[font-size="{size}"]'
                 for n in selected for size in range(20, 29) if f'font-size="{size}"' in text]
    if not selectors:
        return text, rows
    style = '<style id="reading-labels">' + ','.join(selectors) + '{font-size:29px}</style>'
    candidate = text.replace("</head>", style + "</head>", 1)
    checked = measure(page, inline_images(path, candidate))
    if failures(checked) == failures(rows) and all(
        set(after["warnings"]) <= set(before["warnings"]) for before, after in zip(rows, checked, strict=True)
    ) and sum(len(r["warnings"]) for r in checked) < sum(len(r["warnings"]) for r in rows):
        return candidate, checked
    return text, rows


def inspect(page, path, apply):
    text = path.read_text(encoding="utf-8")
    source = json.loads(path.with_name("content.json").read_text(encoding="utf-8"))
    flags = {}
    try:
        if build(source) != text:
            flags["source_diff"] = True
    except (ValueError, KeyError, TypeError) as exc:
        flags["build_error"] = str(exc)
    rendered = inline_images(path, text)
    rows = measure(page, rendered)
    before = failures(rows)
    original_rows = rows
    changed = {}
    draft = json.loads(path.with_name("publication.json").read_text())["status"] == "reviewing"
    legacy = draft and flags.get("source_diff")
    if apply and legacy and (before or (IMAGE.search(text) and 'id="reading-fit"' not in text)):
        base = re.sub(r'<style id="reading-fit">.*?</style>', '', text, flags=re.S)
        base = re.sub(r' data-fit="[1234]"', '', base)
        if base != text:
            rendered = inline_images(path, base)
            rows = measure(page, rendered)
        changed = repair(page, rendered, rows)
        candidate = styled(base, changed)
        after = measure(page, inline_images(path, candidate))
        if len(rows) == len(after) and all(before.get(n) == errors for n, errors in failures(after).items()):
            text, rows = candidate, after
        else:
            rows = original_rows
            changed = {}
    if apply and legacy:
        if 'data-fit="' in text:
            text, rows = improve_labels(page, path, text, rows)
        text = separate_figures(path, text)
        if 'name="reading-edition"' not in text:
            text = text.replace("</head>", '<meta name="reading-edition" content="revised"></head>', 1)
        if text != path.read_text(encoding="utf-8"):
            path.write_text(text, encoding="utf-8")
    if failures(rows):
        flags["layout"] = failures(rows)
    for r in rows:
        if r["warnings"]:
            flags.setdefault("warnings", {})[r["page"]] = r["warnings"]
    flags.update(editorial_checks(text))
    return dict(path=str(path.relative_to(ROOT)), pages=len(rows), before=before,
                adjusted=changed, flags=flags, sha256=hashlib.sha256(text.encode()).hexdigest())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--sample", type=int, metavar="SEED")
    parser.add_argument("--topic")
    parser.add_argument("--shard", type=int, choices=(0, 1))
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args()
    roots = {r["id"]: note_dir(r) for r in load()}
    paths = sorted((roots[args.topic] if args.topic else ROOT / "notes").rglob("note.html"))
    if args.sample is not None:
        paths = sample(paths, args.sample)
    if args.shard is not None:
        paths = [p for p in paths if int(hashlib.sha256(p.parts[-4].encode()).hexdigest(), 16) % 2 == args.shard]
    if not paths:
        parser.error("no notes")
    from playwright.sync_api import sync_playwright
    counts = Counter()
    with sync_playwright() as pw, args.out.open("w", encoding="utf-8") as out:
        browser = pw.chromium.launch()
        page = browser.new_page(viewport={"width": 1150, "height": 1500})
        page.route("**/*", lambda route: route.abort())
        for path in paths:
            if path.parents[2] != roots[path.parts[-4]]:
                raise ValueError(path)
            result = inspect(page, path, args.apply)
            counts.update(result["flags"].keys())
            print(json.dumps(result, ensure_ascii=False), file=out, flush=True)
        print(browser.version, len(paths), counts)
        browser.close()


if __name__ == "__main__":
    main()
