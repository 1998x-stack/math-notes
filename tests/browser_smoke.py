"""Playwright desktop/mobile smoke test, including actual PNG and ZIP downloads."""
import functools, http.server, threading, zipfile
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1];SITE=ROOT/"_site"
OUT=ROOT/"browser-artifacts";OUT.mkdir(exist_ok=True)
class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*args):pass
server=http.server.ThreadingHTTPServer(("127.0.0.1",0),functools.partial(Quiet,directory=str(ROOT)))
# Serve project under its real base path via a temporary URL mount without altering _site.
# Handler maps /math-notes/* to _site/*, so project-relative links are exercised.
class Mounted(Quiet):
    def translate_path(self,path):
        if path.startswith("/math-notes/"):
            path="/_site/"+path[len("/math-notes/"):]
        return super().translate_path(path)
server.server_close()
server=http.server.ThreadingHTTPServer(("127.0.0.1",0),functools.partial(Mounted,directory=str(ROOT)))
threading.Thread(target=server.serve_forever,daemon=True).start()
base=f"http://127.0.0.1:{server.server_port}/math-notes/"
try:
    with sync_playwright() as w:
        browser=w.chromium.launch(headless=True)
        for label,viewport in [("desktop",{"width":1440,"height":1000}),("mobile",{"width":390,"height":844})]:
            ctx=browser.new_context(viewport=viewport,accept_downloads=True);p=ctx.new_page()
            errors=[]
            p.on("pageerror",lambda err:errors.append(str(err)))
            for path,name in [("","home"),("catalog/index.html","catalog"),("dashboard/index.html","dashboard"),("topics/JUN-G07-S2-C14-003B/index.html","topic"),("domains/plane_geometry/index.html","domain"),("domains/plane_geometry/junior/g07/index.html","domain-grade"),("grades/primary/g01/index.html","grade"),("examples/index.html","examples"),("a-level/index.html","a-level"),("a-level/p3/index.html","a-level-p3")]:
                response=p.goto(base+path,wait_until="domcontentloaded")
                assert response and response.ok,(path,response)
                assert p.locator("h1").count()==1,path
                p.screenshot(path=str(OUT/f"{label}-{name}.png"),full_page=False)
                overflow=p.evaluate("""() => ({width: innerWidth, scroll: document.documentElement.scrollWidth, offenders: [...document.querySelectorAll("body *")].filter(e=>e.getBoundingClientRect().right>innerWidth+2 && !e.closest(".table-scroll")).slice(0,12).map(e=>({tag:e.tagName,cls:String(e.className),right:e.getBoundingClientRect().right,width:e.getBoundingClientRect().width}))})""")
                assert overflow["scroll"] <= overflow["width"] + 1,(label,path,overflow)
                if name=="topic":
                    assert p.locator('input[name="note-language"]:checked').input_value()=="zh-CN"
                    assert p.locator('input[name="note-platform"]:checked').input_value()=="xiaohongshu"
                    p.locator('input[name="note-language"][value="en"]').check(force=True)
                    p.locator('input[name="note-platform"][value="wechat"]').check(force=True)
                    assert "language=en" in p.url and "platform=wechat" in p.url
                    assert "英文 · 微信" in p.locator("[data-variant-status]").inner_text()
                    p.reload();assert p.locator('input[name="note-platform"]:checked').input_value()=="wechat"
                if name=="catalog":
                    p.locator("#q").fill("PRI-G01-S1-C01-001")
                    assert p.locator("[data-topic]:visible").count()==1
                    p.locator("#grade").select_option("primary/g01")
                    assert p.locator("[data-topic]:visible").count()==1
                    assert "grade=primary%2Fg01" in p.url
                    p.reload();assert p.locator("#grade").input_value()=="primary/g01"
                    p.locator("#status").select_option("published")
                    # Exact ID result may be published in future; status filter must match the data attribute.
                    for el in p.locator("[data-topic]:visible").all():assert el.get_attribute("data-status")=="published"
                    p.get_by_role("button",name="重置").click()
                    p.wait_for_function("document.querySelectorAll('[data-topic][hidden]').length===0")
                if name=="examples":
                    with p.expect_download() as dl:p.get_by_role("link",name="下载 PNG ↓").first.click()
                    image=dl.value.path().read_bytes();assert image.startswith(b"\x89PNG\r\n\x1a\n")
                    with p.expect_download() as dl:p.get_by_role("link",name="全部 PNG · ZIP ↓").first.click()
                    with zipfile.ZipFile(dl.value.path()) as z:assert z.read("card-01.png")==image
            assert not errors,errors
            ctx.close()
        browser.close()
    print("Desktop + mobile: navigation, layout widths, search, PNG, ZIP passed.")
finally:
    server.shutdown();server.server_close()
