"""Replay every deterministic gate on one blocked-13 draft, before/after proposed patch ops.

usage:
  scripts/.venv/bin/python data/research/2026-12-04/blocked-13/harness/replay.py KEY
  scripts/.venv/bin/python data/research/2026-12-04/blocked-13/harness/replay.py KEY ops.json

Gates: content.schema.json -> scripts/bundle.py bilingual parity -> communication.py (budgets)
-> build.py + export.py browser audit (real 1080x1440 Chromium). Math review is NOT replayed
(it needs the model); a cached verdict for the current draft is reported when present.
"""
import json, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import verify as V

def main():
    key = sys.argv[1]
    bundle = V.load_bundle(key)
    if len(sys.argv) > 2:
        ops = json.load(open(sys.argv[2]))
        bundle = V.apply(bundle, [(o["path"], o["value"]) for o in ops])
    print("schema :", V.schema(bundle) or "OK")
    par = V.parity(bundle)
    print("parity :", par[0][:600] if par else "OK")
    for line in V.comm(bundle):
        print("comm   :", line)
    for lang in ("zh-CN", "en"):
        for line in V.render(bundle, lang, f"replay-{key}-{lang}"):
            print(f"layout {lang}:", line.strip())
    print("(math review not replayed: model call required)")

if __name__ == "__main__":
    main()
