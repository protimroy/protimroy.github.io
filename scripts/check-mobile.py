#!/usr/bin/env python3
"""Browser reflow tests for production output, at phone/tablet/desktop widths."""
import json
from pathlib import Path
from urllib.parse import urlsplit
from playwright.sync_api import sync_playwright
import subprocess
import tempfile
import time
import urllib.request

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"build"
REPORT=ROOT/"runs/mobile-audit"
REPORT.mkdir(parents=True,exist_ok=True)
cfg=json.loads((ROOT/"publishing.json").read_text())
prefix=cfg.get("prefix","").rstrip("/")
catalog=json.loads((OUT/"research.json").read_text())
routes=[urlsplit(p["url"]).path for p in catalog["pages"]]
if not prefix and (OUT/"search/index.html").exists(): routes.append("/search/")
routes=list(dict.fromkeys(routes))
rows=[]
with tempfile.TemporaryDirectory() as tmp:
    mount=Path(tmp)
    if prefix:
        (mount/prefix.strip("/")).symlink_to(OUT,target_is_directory=True)
    else:
        mount=OUT
    server=subprocess.Popen(["python3","-m","http.server","8769","--bind","127.0.0.1","--directory",str(mount)],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    try:
        for _ in range(40):
            try:
                urllib.request.urlopen("http://127.0.0.1:8769"+routes[0],timeout=1).close()
                break
            except Exception: time.sleep(.25)
        with sync_playwright() as p:
            browser=p.chromium.launch()
            for width,height in [(320,720),(390,844),(768,1024),(1440,900)]:
                for scheme in ("light","dark"):
                    context=browser.new_context(viewport={"width":width,"height":height},device_scale_factor=1,color_scheme=scheme,has_touch=width<800,is_mobile=width<600)
                    page=context.new_page()
                    reference_design=None
                    for route in routes:
                        errors=[]
                        listener=lambda e: errors.append(str(e))
                        page.on("pageerror",listener)
                        response=page.goto("http://127.0.0.1:8769"+route,wait_until="load",timeout=60000)
                        assert response and response.ok,route
                        page.evaluate("document.fonts.ready")
                        page.wait_for_timeout(200)
                        metrics=page.evaluate("""() => {
                          const root=document.documentElement, w=root.clientWidth;
                          const offenders=[...document.querySelectorAll('body *')].filter(el=>{
                            const r=el.getBoundingClientRect();
                            if(r.width<=0||r.height<=0||r.right<=w+2)return false;
                            for(let n=el.parentElement;n&&n!==document.body;n=n.parentElement){
                              if(['auto','scroll','hidden','clip'].includes(getComputedStyle(n).overflowX))return false;
                            }
                            return true;
                          }).slice(0,12).map(e=>({tag:e.tagName,cls:String(e.className).slice(0,100),right:Math.round(e.getBoundingClientRect().right)}));
                          return {viewport:w,scrollWidth:root.scrollWidth,bodyWidth:document.body.scrollWidth,offenders,meta:!!document.querySelector('meta[name=viewport]')};
                        }""")
                        design=page.evaluate("""() => {
                          const shell=document.querySelector('body > .section'), nav=document.querySelector('.navbar'), title=document.querySelector('#content > .title'), subtitle=document.querySelector('#content > .subtitle'), container=document.querySelector('#content'), content=document.querySelector('#content > .content,#content > .article-content > .content');
                          if(!shell||!nav||!title||!subtitle||!container||!content||!document.body.classList.contains('site-reference'))return null;
                          const b=getComputedStyle(document.body), t=getComputedStyle(title), st=getComputedStyle(subtitle), n=getComputedStyle(nav), c=getComputedStyle(content), r=container.getBoundingClientRect();
                          return {font:t.fontFamily,titleSize:t.fontSize,titleWeight:t.fontWeight,titleColor:t.color,subtitleSize:st.fontSize,subtitleColor:st.color,bodyColor:b.color,background:b.backgroundColor,contentFont:c.fontFamily,contentSize:c.fontSize,contentColor:c.color,contentLineHeight:c.lineHeight,navColor:n.color,nav:nav.textContent.replace(/\\s+/g,' ').trim(),shellWidth:Math.round(r.width),shellLeft:Math.round(r.left),titleLeft:Math.round(title.getBoundingClientRect().left),contentLeft:Math.round(content.getBoundingClientRect().left),contentWidth:Math.round(content.getBoundingClientRect().width),apple:!!title.querySelector('svg')};
                        }""")
                        design_required=bool(prefix) or route=="/"
                        design_ok=not design_required or design is not None
                        if design is not None:
                            # Article rails intentionally narrow the desktop reading column.
                            comparable={k:v for k,v in design.items() if k!="contentWidth"}
                            if reference_design is None: reference_design=comparable
                            design_ok=design_ok and comparable==reference_design
                        if design is not None:
                            # The refinement must not replace Bulma's existing scheme.
                            theme_ok=page.evaluate("""() => {
                              const body=document.body, title=document.querySelector('#content > .title'), nav=document.querySelector('.navbar');
                              const sample=()=>[getComputedStyle(body).backgroundColor,getComputedStyle(body).color,getComputedStyle(title).color,getComputedStyle(nav).backgroundColor];
                              const before=sample();
                              body.classList.remove('site-reference');
                              const original=sample();
                              body.classList.add('site-reference');
                              return before.every((value,i)=>value===original[i]);
                            }""")
                            design_ok=design_ok and theme_ok
                        toc=page.locator("details.article-toc:visible").first
                        toc_ok=True
                        if toc.count():
                            if width<1024:
                                toc_ok=not toc.evaluate("(e)=>e.open")
                                toc.locator(":scope > summary").click()
                                toc_ok=toc_ok and toc.evaluate("(e)=>e.open")
                                toc.locator(":scope > summary").click()
                                toc_ok=toc_ok and toc.evaluate("(e)=>getComputedStyle(e).position==='static'")
                            else:
                                # The rail must occupy its own column and track the reading position.
                                toc_ok=toc.evaluate("""e=>{
                                  const main=e.parentElement.querySelector(':scope > .content');
                                  const r=e.getBoundingClientRect(), m=main.getBoundingClientRect();
                                  const links=[...e.querySelectorAll('.table-of-contents a[href^="#"]')];
                                  return e.open && getComputedStyle(e).position==='sticky' &&
                                    r.left>=m.right-1 && r.width>0 &&
                                    links.filter(a=>a.getAttribute('aria-current')==='location').length===1;
                                }""")
                                # Exercise the sticky behavior on articles long enough to scroll.
                                sticky=page.evaluate("""()=>{
                                  const e=document.querySelector('.article-toc');
                                  const p=e.parentElement.getBoundingClientRect();
                                  const initial=e.getBoundingClientRect();
                                  const offset=parseFloat(getComputedStyle(e).top);
                                  const dy=Math.max(0,initial.top-offset+60);
                                  if(document.documentElement.scrollHeight-innerHeight<dy ||
                                     p.bottom-dy<offset+initial.height+10) return null;
                                  window.scrollTo(0,dy);
                                  return {offset,dy};
                                }""")
                                if sticky is not None:
                                    page.wait_for_timeout(100)
                                    toc_ok=toc_ok and abs(toc.evaluate("e=>e.getBoundingClientRect().top")-sticky["offset"])<=2
                                    page.evaluate("window.scrollTo(0,0)")
                                    page.wait_for_timeout(100)
                        # Search depends on other separately deployed subsite indexes; do not treat
                        # absent sibling builds as a rendering failure in isolated CI.
                        good=metrics["meta"] and metrics["scrollWidth"]<=metrics["viewport"]+2 and metrics["viewport"]<=width+2 and toc_ok and design_ok
                        record={"route":route,"width":width,"scheme":scheme,"pass":bool(good),"toc_ok":bool(toc_ok),"design_ok":bool(design_ok),"design":design,"page_errors":errors,**metrics}
                        rows.append(record)
                        if not good or width in (390,1440) or route in (routes[0],routes[-1]):
                            name=(route.strip("/").replace("/","-") or "home")+f"-{width}-{scheme}.png"
                            page.screenshot(path=str(REPORT/name),full_page=False)
                        page.remove_listener("pageerror",listener)
                        print(json.dumps(record),flush=True)
                    context.close()
            browser.close()
    finally:
        server.terminate()
        server.wait(timeout=10)
(REPORT/"report.json").write_text(json.dumps(rows,indent=2))
bad=[r for r in rows if not r["pass"]]
print(f"Mobile and desktop reflow: {len(rows)-len(bad)}/{len(rows)} passed")
if bad: raise SystemExit(1)
