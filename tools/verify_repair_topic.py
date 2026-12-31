"""Verify one repaired topic with the controller's own gates (read-only)."""
import argparse
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / ".pi/skills/math-note-design/scripts"))
import pi_repair as r  # noqa: E402
from build import build  # noqa: E402
from communication import review  # noqa: E402
from note_audit import measure, failures, inline_images  # noqa: E402
from check_variants import check  # noqa: E402
from build_site import read_cards  # noqa: E402
from playwright.sync_api import sync_playwright  # noqa: E402


def changed_paths():
    """Every path git reports as changed, both sides of a rename included (NUL-separated porcelain)."""
    out = subprocess.run(
        ["git", "-c", "core.quotepath=false", "status", "--porcelain=v1", "-z", "-uall"],
        cwd=ROOT, capture_output=True, text=True,
    ).stdout
    parts = out.split("\0")
    paths, i = [], 0
    while i < len(parts):
        entry = parts[i]
        if not entry:
            i += 1
            continue
        code, path = entry[:2], entry[3:]
        paths.append(path)
        if "R" in code or "C" in code:  # rename/copy: the next NUL field is the source path
            if i + 1 < len(parts) and parts[i + 1]:
                paths.append(parts[i + 1])
            i += 1
        i += 1
    return paths


def main(argv=None, *, candidate=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("topic")
    parser.add_argument("--allow-noop", action="store_true", help="accept a clean working tree (already-committed evidence)")
    parser.add_argument("--allow-catalog-paths", action="store_true",
                        help="also tolerate data/topics/** + data/views/** (catalog metadata fixes only)")
    args = parser.parse_args(argv)
    topic = args.topic
    if topic not in r.ROWS:
        print(json.dumps({"topic": topic, "ok": False, "problems": [f"unknown topic: {topic}"]}, ensure_ascii=False, indent=1))
        return 1

    problems = []
    try:
        base = r.note_dir(r.ROWS[topic])
    except Exception as exc:
        print(json.dumps({"topic": topic, "ok": False, "problems": [f"note_dir failed: {exc}"]}, ensure_ascii=False, indent=1))
        return 1
    rel = str(base.relative_to(ROOT))
    paths = changed_paths() if candidate is None else []
    outside = [p for p in paths if not p.startswith(rel + "/")]
    # Sibling topics being repaired concurrently are fine; anything outside notes/** is not,
    # except the .state/ snapshot, and — only with --allow-catalog-paths — a catalog metadata
    # fix (data/topics/**, data/views/**), which is never allowed during an ordinary topic repair.
    allowed = ("notes/", ".state/")
    if args.allow_catalog_paths:
        allowed += ("data/topics/", "data/views/")
    stray = [p for p in outside if not p.startswith(allowed)]
    if stray:
        problems.append(f"paths outside allowed roots: {stray[:5]}")
    ours = [p for p in paths if p.startswith(rel + "/")]
    if not ours and not args.allow_noop:
        problems.append("no change under this topic")

    if candidate is not None:
        base = candidate
    decks = {}
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        page = browser.new_page(viewport={"width": 1150, "height": 1500})
        page.route("**/*", lambda route: route.abort())
        for lang in r.LANGS:
            for platform in r.PLATFORM_SLOTS:
                slot = f"{lang}/{platform}"
                folder = base / lang / platform
                try:
                    deck = r.read(folder / "content.json")
                    pub = r.read(folder / "publication.json")
                    html = (folder / "note.html").read_text(encoding="utf-8")
                    png_manifest = r.read(folder / "png/manifest.json")
                except Exception as exc:
                    problems.append(f"{slot}: unreadable variant: {exc}")
                    continue
                decks[lang, platform] = deck
                if pub.get("status") != "reviewing":
                    problems.append(f"{slot}: publication status {pub.get('status')}")
                head = subprocess.run(["git", "show", f"HEAD:{rel}/{slot}/publication.json"],
                                      cwd=ROOT, capture_output=True, text=True).stdout
                try:
                    if head and json.loads(head) != pub:
                        problems.append(f"{slot}: publication.json changed")
                except json.JSONDecodeError:
                    problems.append(f"{slot}: HEAD publication.json unreadable")
                try:
                    doc = build(deck)
                except Exception as exc:
                    problems.append(f"{slot}: build failed: {exc}")
                    continue
                if doc != html:
                    problems.append(f"{slot}: note.html out of sync with content.json")
                comm = review(deck)
                if comm.get("status") == "FAIL":
                    problems.append(f"{slot}: communication FAIL {comm['errors'][:3]}")
                rendered = inline_images(folder / "note.html", html)
                try:
                    bad = failures(measure(page, rendered))
                    if bad:
                        problems.append(f"{slot}: layout {str(bad)[:200]}")
                except Exception as exc:
                    problems.append(f"{slot}: measure failed: {exc}")
                try:
                    errs, _ = r.probe(page, rendered)
                    if errs:
                        problems.append(f"{slot}: probe {str(errs)[:160]}")
                except Exception as exc:
                    problems.append(f"{slot}: probe failed: {exc}")
                try:
                    png = folder / "png"
                    names = read_cards(png, png_manifest)
                    if len(names) != len(deck["cards"]) or {p.name for p in png.iterdir()} != {*names, "manifest.json"}:
                        problems.append(f"{slot}: png manifest mismatch")
                except Exception as exc:
                    problems.append(f"{slot}: png manifest failed: {exc}")
        browser.close()

    if decks:
        try:
            r.parity(decks)
        except Exception as exc:
            problems.append(f"parity: {str(exc)[:200]}")
        try:
            check(list(decks.values()))
        except Exception as exc:
            problems.append(f"check_variants: {str(exc)[:200]}")
    print(json.dumps({"topic": topic, "ok": not problems, "problems": problems}, ensure_ascii=False, indent=1))
    return 0 if not problems else 1


if __name__ == "__main__":
    sys.exit(main())
