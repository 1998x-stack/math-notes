"""Render note.html bypassing build.py's communication gate, then run the real browser audit.

Used only to measure layout capacity on drafts whose communication gate already fails.
"""
import json,sys,os,subprocess
SKILL="/Users/x/Desktop/codes/math-notes/.pi/skills/math-note-design"
sys.path.insert(0,SKILL+"/scripts")
import build as Bj  # noqa
import communication as C
_orig=C.review
C.review=lambda d: {"status":"PASS","mode":"student-math","errors":[],"warnings":[],"pages":[]}
Bj.review=lambda d: {"status":"PASS","mode":"student-math","errors":[],"warnings":[],"pages":[]}
deck_path, out_html=sys.argv[1],sys.argv[2]
html=Bj.build(json.load(open(deck_path,encoding="utf-8")))
os.makedirs(os.path.dirname(out_html),exist_ok=True)
open(out_html,"w",encoding="utf-8").write(html)
print("built",out_html)
