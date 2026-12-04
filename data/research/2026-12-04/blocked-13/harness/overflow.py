import json,sys
from playwright.sync_api import sync_playwright
JS=r'''() => [...document.querySelectorAll('.card')].map((c,i)=>{
 const res=[];
 for(const bk of c.querySelectorAll('.block')){const q=bk.getBoundingClientRect();
   for(const ch of bk.children){const z=ch.getBoundingClientRect();
     const ov=Math.round((z.bottom-(q.bottom+2))*10)/10; const hov=Math.round(((z.right>q.right+2)?(z.right-q.right):0)*10)/10;
     if(ov>0||hov>0) res.push({tag:ch.tagName,overflowY:ov,overflowX:hov,blockH:Math.round(q.height*10)/10,childH:Math.round(z.height*10)/10,text:(ch.textContent||'').trim().slice(0,70)})}}
 return {page:i+1,layout:c.dataset.layout,overflows:res}})'''
with sync_playwright() as w:
    b=w.chromium.launch(headless=True,args=['--disable-dev-shm-usage'])
    p=b.new_page(viewport={'width':1150,'height':1500},device_scale_factor=1)
    p.set_content(open(sys.argv[1],encoding='utf-8').read(),wait_until='load');p.evaluate('document.fonts.ready')
    print(json.dumps([x for x in p.evaluate(JS) if x['overflows']],ensure_ascii=False,indent=1))
    b.close()
