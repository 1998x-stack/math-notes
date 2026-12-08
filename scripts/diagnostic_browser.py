"""Draft-only DOM diagnostics. Never produce release HTML, PNG, manifest or seal."""
import argparse,json,shutil,sys
from pathlib import Path

CAPACITY_JS=r"""() => [...document.querySelectorAll('.card')].map((card,i)=>{
 const rect=e=>e.getBoundingClientRect(), c=card.querySelector('.content'), cr=rect(c), cs=getComputedStyle(c);
 const elements=[...c.children].filter(e=>getComputedStyle(e).display!=='none');
 return {page:i+1,content_height:cr.height,available_height:cr.height-parseFloat(cs.paddingTop)-parseFloat(cs.paddingBottom),
 sections:elements.map(e=>({name:e.className||e.tagName,height:rect(e).height,scroll_height:e.scrollHeight,client_height:e.clientHeight})),
 blocks:[...c.querySelectorAll('.block')].map((b,j)=>({index:j,available_height:rect(b).height,
 required_height:Math.max(0,...[...b.children].map(e=>rect(e).bottom-rect(b).top)),
 deficit:Math.max(0,...[...b.children].map(e=>rect(e).bottom-rect(b).bottom))})),
 headline_lines:rect(c.querySelector('h1')).height/parseFloat(getComputedStyle(c.querySelector('h1')).lineHeight)};
})"""

# Typed measurements mirror only the specified existing audit predicates.
# Element identity is a DOM structural path within the page, not a persistent
# card identity across split/reorder operations. The original audit is authoritative.
TYPED_JS=r"""() => [...document.querySelectorAll('.card')].flatMap((card,i)=>{
 const issues=[], root=card.querySelector('.content');
 const identity=e=>{const path=[];while(e&&e!==root){let parent=e.parentElement;if(!parent)return null;path.unshift(e.tagName.toLowerCase()+':'+[...parent.children].indexOf(e));e=parent;}return path.join('/');};
 const emit=(code,e,value,limit,message)=>{const element=identity(e);if(element!==null)issues.push({code,page:i+1,element,metric:'overflow_px',measured:value,allowed:limit,excess_px:Math.max(0,value-limit),message});};
 for(const e of card.querySelectorAll('.content > *, .block, math, h1, h2, p, figcaption, .takeaway, .eyebrow')){
  if(!root.contains(e))continue;
  const cs=getComputedStyle(e);
  if(e.scrollWidth>e.clientWidth+3&&e.clientWidth>0)emit('LAYOUT_HORIZONTAL_OVERFLOW',e,e.scrollWidth-e.clientWidth,3,'horizontal overflow: '+e.tagName);
  if(e.scrollHeight>e.clientHeight+3&&e.clientHeight>0&&['hidden','clip','scroll','auto'].includes(cs.overflowY))emit('LAYOUT_CLIPPED_VERTICAL_OVERFLOW',e,e.scrollHeight-e.clientHeight,3,'clipped vertical overflow: '+e.tagName);
 }
 return issues;
})"""

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("source",type=Path);p.add_argument("--skill",required=True,type=Path)
    args=p.parse_args()
    sys.path.insert(0,str(args.skill/"scripts"))
    import build
    from audit import AUDIT_JS
    from playwright.sync_api import sync_playwright
    import xml.etree.ElementTree as ET
    deck=json.loads(args.source.read_text(encoding="utf-8"))
    # Communication is diagnosed separately. Only the in-memory draft build's
    # duplicate communication check is bypassed; all other build checks remain.
    original=build.review
    try:
        build.review=lambda d:{"status":"PASS","errors":[]}
        try: html=build.build(deck)
        except (ValueError,KeyError,TypeError,ET.ParseError) as e:
            print(json.dumps({"status":"FAIL","errors":[str(e)],"pages":[]}));return 0
    finally: build.review=original
    with sync_playwright() as w:
        browser=w.chromium.launch(executable_path=shutil.which("chromium") or shutil.which("google-chrome"),headless=True,args=["--disable-dev-shm-usage"])
        try:
            page=browser.new_page(viewport={"width":1150,"height":1500},device_scale_factor=1)
            page.route("**/*",lambda route:route.continue_() if route.request.url.startswith("file:") else route.abort())
            page.set_content(html,wait_until="load");page.evaluate("document.fonts.ready")
            pages=page.evaluate(AUDIT_JS);capacity=page.evaluate(CAPACITY_JS);typed=page.evaluate(TYPED_JS)
            print(json.dumps({"status":"PASS" if pages and all(not x["errors"] for x in pages) else "FAIL",
                 "errors":[] if pages else ["no cards"],"pages":pages,"capacity":capacity,"typed_issues":typed,
                 "browser_version":browser.version,"scope":"DRAFT_ONLY"},ensure_ascii=False))
        finally:browser.close()
    return 0

if __name__=="__main__":raise SystemExit(main())
