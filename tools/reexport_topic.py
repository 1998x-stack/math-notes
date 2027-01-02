"""Rebuild note.html and png/ for all six variants of one topic from content.json."""

import argparse, json, shutil, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / ".pi/skills/math-note-design/scripts"))
import pi_repair as r
from build import build
from communication import review

SKILL = ROOT / ".pi/skills/math-note-design/scripts"


def rebuild(base):
    py = sys.executable
    for lang in r.LANGS:
        for platform in r.PLATFORM_SLOTS:
            folder = base / lang / platform
            deck = r.read(folder / "content.json")
            comm = review(deck)
            if comm.get("status") == "FAIL":
                print("communication FAIL", lang, platform, comm["errors"][:3])
                raise ValueError("export failed")
            doc = build(deck)
            (folder / "note.html").write_text(doc, encoding="utf-8")
            with tempfile.TemporaryDirectory() as tmp:
                out = Path(tmp) / "png"
                done = subprocess.run(
                    [
                        py,
                        str(SKILL / "export.py"),
                        str(folder / "note.html"),
                        "--out",
                        str(out),
                    ],
                    capture_output=True,
                    text=True,
                )
                if done.returncode:
                    print(
                        "export failed",
                        lang,
                        platform,
                        done.stdout[-300:],
                        done.stderr[-300:],
                    )
                    raise ValueError("export failed")
                manifest = json.loads((out / "manifest.json").read_text())
                if len(manifest["files"]) != len(deck["cards"]):
                    print("card count mismatch", lang, platform)
                    raise ValueError("export failed")
                target = folder / "png"
                if target.is_symlink():
                    print("refusing symlinked png directory", lang, platform, target)
                    raise ValueError("export failed")
                target.mkdir(parents=True, exist_ok=True)
                for old in target.iterdir():
                    if old.is_symlink() or old.is_file():
                        if old.name != ".gitkeep":
                            old.unlink()
                for new in out.iterdir():
                    if new.name != ".gitkeep":
                        shutil.copyfile(new, target / new.name)
            print("rebuilt", lang, platform, len(deck["cards"]), "cards")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("topic")
    args = parser.parse_args()
    topic = args.topic
    if topic not in r.ROWS:
        print("unknown topic:", topic)
        sys.exit(1)
    base = r.note_dir(r.ROWS[topic])
    if base.is_symlink() or any(p.is_symlink() for p in base.rglob("*")):
        print("refusing linked path in topic", base)
        sys.exit(1)
    rebuild(base)
