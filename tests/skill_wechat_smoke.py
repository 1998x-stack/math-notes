"""Run actual Chromium layout/branding audit of WeChat Chinese and English sample decks."""
import sys,json
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
SKILL=ROOT/".pi/skills/math-note-design"
sys.path.insert(0,str(SKILL/"scripts"))
from build import build
from audit import AUDIT_JS
with sync_playwright() as w:
    browser=w.chromium.launch(headless=True)
    p=browser.new_page(viewport={"width":1150,"height":1500})
    count=0
    for sample in ["primary-fractions","primary-fractions-en","a-level-differentiation-en"]:
        d=json.loads((SKILL/"examples"/(sample+".json")).read_text())
        d["platform"]="wechat"
        p.set_content(build(d));p.evaluate("document.fonts.ready")
        results=p.evaluate(AUDIT_JS)
        assert len(results)==len(d["cards"]) and not any(x["errors"] for x in results),results
        count+=len(results)
    browser.close()
print(f"WeChat real Chromium layout/brand checks: {count} sample cards passed")
