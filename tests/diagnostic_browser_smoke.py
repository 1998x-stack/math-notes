"""Actual Chromium draft diagnostics smoke; no assets may be produced."""
from copy import deepcopy
import json,subprocess,sys,tempfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts.core import SKILL
from scripts.tests.test_pipeline import sample

def run(deck):
    with tempfile.TemporaryDirectory() as d:
        p=Path(d)/"deck.json";p.write_text(json.dumps(deck,ensure_ascii=False),encoding="utf-8")
        result=json.loads(subprocess.check_output([sys.executable,str(ROOT/"scripts/diagnostic_browser.py"),str(p),"--skill",str(SKILL)],text=True,timeout=90))
        assert list(Path(d).iterdir())==[p],"diagnostic unexpectedly wrote release artifacts"
        return result

def main():
    good=sample()["en"]
    r=run(good)
    assert r["status"]=="PASS",r
    assert len(r["capacity"])==1 and r["capacity"][0]["content_height"]>0,r
    assert isinstance(r["typed_issues"],list),r
    # Deliberately overload a valid draft (not an invalid schema).
    bad=deepcopy(good)
    block={"title":"Long explanation","text":"Wide explanatory words. "*7}
    bad["cards"][0]["blocks"]=[deepcopy(block) for _ in range(6)]
    r=run(bad)
    assert r["status"]=="FAIL" and r["pages"] and any(x["errors"] for x in r["pages"]),r
    print("Draft DOM diagnostic browser smoke PASS (actual Chromium; no release assets)")
if __name__=="__main__":main()
