"""End-to-end six-edition fixture: actual Skill render, real PNG/ZIP and browser switching.
Temporary assets never enter the published catalog or preview.
"""
import functools, http.server, json, shutil, subprocess, sys, tempfile, threading, zipfile
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
SKILL=ROOT/".pi/skills/math-note-design"
sys.path.insert(0,str(ROOT/"tools"))
from build_site import package, variant_panel, page_shell
from catalog import PLATFORM_SLOTS, LANGUAGE_SLOTS, variant_id
sys.path.insert(0,str(SKILL/"scripts"))
from build import build
class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*args):pass
with tempfile.TemporaryDirectory(prefix="math-notes-editions-") as tmp:
    work=Path(tmp);site=work/"site";(site/"assets").mkdir(parents=True)
    for name in ("library.css","library.js","note-reader.css","note-reader.js"):shutil.copyfile(ROOT/"site"/name,site/"assets"/name)
    assets=[];expected={}
    for locale in LANGUAGE_SLOTS:
        sample="primary-fractions" if locale=="zh-CN" else "primary-fractions-en"
        original=json.loads((SKILL/"examples"/(sample+".json")).read_text())
        for platform in PLATFORM_SLOTS:
            d={**original,"platform":platform}
            # Preserve the English source locale, en or en-GB, and use its own localized text.
            if locale=="zh-CN":d["language"]="zh-CN"
            else:assert d["language"] in {"en","en-GB"}
            variant=variant_id(platform,d["language"]);folder=work/variant;folder.mkdir()
            note=folder/"note.html";note.write_text(build(d),encoding="utf-8")
            subprocess.run([sys.executable,str(SKILL/"scripts/export.py"),str(note),"--out",str(folder/"png")],check=True,capture_output=True,text=True)
            asset=package(site,"downloads/"+variant,folder/"png",note,{"title":"TEST ONLY — "+variant,"variant":variant,"status":"published","platform":platform,"language":d["language"]})
            assets.append(asset);expected[(locale,platform)]=asset
    (site/"index.html").write_text(page_shell("index.html","Edition fixture","Temporary test fixture",'<h1>Edition fixture</h1>'+variant_panel("index.html",assets)),encoding="utf-8")
    server=http.server.ThreadingHTTPServer(("127.0.0.1",0),functools.partial(Quiet,directory=str(site)))
    threading.Thread(target=server.serve_forever,daemon=True).start()
    base=f"http://127.0.0.1:{server.server_port}/"
    try:
        with sync_playwright() as w:
            browser=w.chromium.launch(headless=True)
            for locale in LANGUAGE_SLOTS:
                for platform in PLATFORM_SLOTS:
                    # Isolate browser automatic-download permissions and scroll state for each case.
                    ctx=browser.new_context(viewport={"width":390,"height":844},accept_downloads=True)
                    p=ctx.new_page();p.goto(base)
                    assert p.locator("[data-note-deck]:visible").count()==1
                    assert p.locator("[data-note-deck]:visible").get_attribute("data-platform")=="xiaohongshu"
                    assert p.locator("[data-note-deck]:visible").get_attribute("data-language")=="zh-CN"
                    print(f"Testing {locale}/{platform}",flush=True)
                    p.locator(f'label.variant-choice:has(input[name="note-language"][value="{locale}"])').click()
                    p.locator(f'label.variant-choice:has(input[name="note-platform"][value="{platform}"])').click()
                    chosen=p.locator("[data-note-deck]:visible")
                    assert chosen.count()==1
                    assert chosen.get_attribute("data-platform")==platform
                    assert chosen.get_attribute("data-language")==locale
                    assert not p.locator("[data-variant-empty]").is_visible()
                    asset=expected[(locale,platform)];folder=site/asset["route"]
                    png=chosen.get_by_role("link",name="下载 PNG ↓").first
                    assert png.get_attribute("href")==asset["route"]+"/card-01.png"
                    assert png.get_attribute("download").endswith("-card-01.png")
                    assert p.request.get(base+png.get_attribute("href")).body()==(folder/"card-01.png").read_bytes()
                    png.scroll_into_view_if_needed()
                    # Dispatch a trusted pointer click after scroll and layout stabilization.
                    p.wait_for_timeout(150)
                    with p.expect_download(timeout=15000) as dl:png.click()
                    assert dl.value.path().read_bytes()==(folder/"card-01.png").read_bytes()
                    zip_link=chosen.get_by_role("link",name="全部 PNG · ZIP ↓")
                    assert zip_link.get_attribute("href")==asset["route"]+"/images.zip"
                    zip_link.scroll_into_view_if_needed()
                    p.wait_for_timeout(150)
                    with p.expect_download(timeout=15000) as dl:zip_link.click()
                    with zipfile.ZipFile(dl.value.path()) as z:
                        assert z.namelist()==asset["files"]
                        assert all(z.read(n)==(folder/n).read_bytes() for n in asset["files"])
                    href=chosen.get_by_role("link",name="阅读 HTML").get_attribute("href")
                    r=p.request.get(base+href);assert r.ok and f'data-platform="{platform}"' in r.text() and f'data-language="{asset["language"]}"' in r.text()
                    assert "note-reader.js" in r.text()
                    reader=ctx.new_page();reader.goto(base+href,wait_until="domcontentloaded")
                    reader.locator(".reader-ready").wait_for()
                    assert reader.locator(".reader-counter").inner_text().endswith(" / "+str(len(asset["files"])))
                    if len(asset["files"])>1:
                        reader.locator(".reader-next").click()
                        assert reader.locator(".reader-counter").inner_text().startswith("2 / ")
                    reader.close()
                    ctx.close()
            browser.close()
    finally:
        server.shutdown();server.server_close()
    print(f"Six edition switch + exact PNG/ZIP/HTML checks passed, {sum(len(a['files']) for a in assets)} temporary rendered PNGs; no production records.")
