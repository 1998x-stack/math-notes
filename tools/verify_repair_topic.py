"""Verify a subagent-repaired topic with the controller's own gates (read-only)."""
import json, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / ".pi/skills/math-note-design/scripts"))
import pi_repair as r
from build import build
from communication import review
from note_audit import measure, failures, inline_images
from check_variants import check
from build_site import read_cards
from playwright.sync_api import sync_playwright

def main(topic):
    problems = []
    base = r.note_dir(r.ROWS[topic])
    rel = str(base.relative_to(ROOT))
    changed = subprocess.run(["git", "-c", "core.quotepath=false", "status", "--porcelain"], cwd=ROOT, capture_output=True, text=True).stdout.splitlines()
    paths = [l[3:].strip().strip('"') for l in changed if l.strip()]
    outside = [p for p in paths if not p.startswith(rel + "/")]
    # sibling topics being repaired concurrently are fine; anything outside notes/** is not,
    # except the .state/ snapshot, and — only with --allow-catalog-paths — a catalog metadata
    # fix (data/topics/**, data/views/**), which is never allowed during an ordinary topic repair.
    allowed = ("notes/", ".state/")
    if "--allow-catalog-paths" in sys.argv:
        allowed += ("data/topics/", "data/views/")
    stray = [p for p in outside if not p.startswith(allowed)]
    if stray:
        problems.append(f"paths outside allowed roots: {stray[:5]}")
    ours = [p for p in paths if p.startswith(rel + "/")]
    if not ours and "--allow-noop" not in sys.argv:
        problems.append("no change under this topic")
    decks = {}
    with sync_playwright() as pw:
        browser = pw.chromium.launch(); page = browser.new_page(viewport={"width": 1150, "height": 1500})
        page.route("**/*", lambda route: route.abort())
        for lang in r.LANGS:
            for platform in r.PLATFORM_SLOTS:
                folder = base / lang / platform
                deck = r.read(folder / "content.json")
                decks[lang, platform] = deck
                pub = r.read(folder / "publication.json")
                if pub["status"] != "reviewing":
                    problems.append(f"{lang}/{platform}: publication status {pub['status']}")
                head = subprocess.run(["git", "show", f"HEAD:{rel}/{lang}/{platform}/publication.json"],
                                      cwd=ROOT, capture_output=True, text=True).stdout
                if head and json.loads(head) != pub:
                    problems.append(f"{lang}/{platform}: publication.json changed")
                try:
                    doc = build(deck)
                except Exception as exc:
                    problems.append(f"{lang}/{platform}: build failed: {exc}"); continue
                if doc != (folder / "note.html").read_text(encoding="utf-8"):
                    problems.append(f"{lang}/{platform}: note.html out of sync with content.json")
                comm = review(deck)
                if comm.get("status") == "FAIL":
                    problems.append(f"{lang}/{platform}: communication FAIL {comm['errors'][:3]}")
                rows = measure(page, inline_images(folder / "note.html", (folder / "note.html").read_text(encoding="utf-8")))
                bad = failures(rows)
                if bad:
                    problems.append(f"{lang}/{platform}: layout {str(bad)[:200]}")
                errs, _ = r.probe(page, inline_images(folder / "note.html", (folder / "note.html").read_text(encoding="utf-8")))
                if errs:
                    problems.append(f"{lang}/{platform}: probe {str(errs)[:160]}")
                png = folder / "png"
                names = read_cards(png, r.read(png / "manifest.json"))
                if len(names) != len(deck["cards"]) or {p.name for p in png.iterdir()} != {*names, "manifest.json"}:
                    problems.append(f"{lang}/{platform}: png manifest mismatch")
        browser.close()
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
    sys.exit(main(sys.argv[1]))
