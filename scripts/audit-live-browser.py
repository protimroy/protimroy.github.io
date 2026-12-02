#!/usr/bin/env python3
"""Production browser checks across the public collections; no synthetic analytics."""
import json
from pathlib import Path
from urllib.parse import urlsplit
from playwright.sync_api import sync_playwright

BASE="https://www.protimroy.com"
OUT=Path("runs/production-audit"); OUT.mkdir(parents=True,exist_ok=True)
cfg=json.loads(Path("publishing.json").read_text())
TOKEN=cfg["analytics_site_token"]
rows=[]; errors=[]; docs=[]
with sync_playwright() as p:
    request=p.request.new_context(base_url=BASE,timeout=25000)
    for prefix in ("","/pro-log","/engineering-log"):
        resp=request.get(prefix+"/search-index.json"); assert resp.ok, prefix
        index=resp.json(); docs.extend((prefix,d) for d in index["pages"])
    routes=sorted({urlsplit(d["url"]).path for _,d in docs}|{"/search/"})
    for engine in ("chromium","webkit"):
        browser=getattr(p,engine).launch()
        for width,height in ((320,720),(390,844),(768,1024),(1440,900)):
            for scheme in ("light","dark"):
                context=browser.new_context(viewport={"width":width,"height":height},color_scheme=scheme,has_touch=width<800,is_mobile=width<600)
                # Do not generate artificial analytics traffic in the audit.
                context.route("**/*cloudflareinsights.com/**",lambda route: route.abort())
                page=context.new_page()
                for route in routes:
                    try:
                        resp=page.goto(BASE+route,wait_until="domcontentloaded",timeout=30000)
                        assert resp and resp.ok, "HTTP navigation failed"
                        page.evaluate("Promise.race([document.fonts.ready,new Promise(r=>setTimeout(r,3000))])")
                        metrics=page.evaluate("""() => {
                            const root=document.documentElement;
                            const scripts=[...document.querySelectorAll('script[data-cf-beacon]')];
                            return {viewport:root.clientWidth,scrollWidth:root.scrollWidth,
                                viewportMeta:!!document.querySelector('meta[name=viewport]'),
                                beacons:scripts.map(s=>({src:s.src,data:s.getAttribute('data-cf-beacon')}))};
                        }""")
                        ok=metrics["viewportMeta"] and metrics["viewport"]<=width+2 and metrics["scrollWidth"]<=metrics["viewport"]+2
                        beacons=metrics.pop("beacons")
                        beacon_ok=len(beacons)==1 and beacons[0]["src"]=="https://static.cloudflareinsights.com/beacon.min.js" and json.loads(beacons[0]["data"]).get("token")==TOKEN
                        toc=page.locator("details.article-toc:visible").first
                        toc_ok=True
                        if width<1024 and toc.count():
                            toc_ok=not toc.evaluate("(e)=>e.open")
                            toc.locator(":scope > summary").click(timeout=5000)
                            toc_ok=toc_ok and toc.evaluate("(e)=>e.open")
                        record={"engine":engine,"route":route,"width":width,"scheme":scheme,"pass":bool(ok and beacon_ok and toc_ok),"beacon_ok":beacon_ok,"toc_ok":bool(toc_ok),**metrics}
                        if not record["pass"]: errors.append(record)
                        rows.append(record); print(json.dumps(record),flush=True)
                        if not record["pass"] or (route in ("/","/pro-log/","/engineering-log/","/search/","/farout-llms/") and width in (390,1440)):
                            name=(route.strip("/").replace("/","-") or "home")
                            page.screenshot(path=str(OUT/f"{engine}-{name}-{width}-{scheme}.png"),timeout=10000)
                    except Exception as e:
                        errors.append({"engine":engine,"route":route,"width":width,"scheme":scheme,"error":str(e)})
                context.close()
        # Verify the actual cross-site search UI with every live index.
        context=browser.new_context();context.route("**/*cloudflareinsights.com/**",lambda route: route.abort())
        page=context.new_page()
        try:
            page.goto(BASE+"/search/",wait_until="domcontentloaded")
            page.wait_for_function("document.querySelector('#status').textContent.includes('public pages available')",timeout=30000)
            assert page.locator("#status").inner_text()==f"{len(routes)-1} public pages available."
            for prefix,scope in (("","home"),("/pro-log","research"),("/engineering-log","engineering")):
                candidates=[d for pre,d in docs if pre==prefix and urlsplit(d["url"]).path!=prefix+"/"] or [d for pre,d in docs if pre==prefix]
                d=candidates[0]
                # One word from the target title; avoid punctuation tokenization.
                import re
                query=max(re.findall(r"[\w-]+",d["title"]),key=len)
                page.locator("#query").fill(query);page.locator("#scope").select_option(scope)
                page.locator("#search-form button").click()
                assert page.locator("#results li").count()>0,(scope,query)
                links=page.locator("#results h2 a").evaluate_all("(els)=>els.map(e=>e.pathname)")
                assert urlsplit(d["url"]).path in links,(scope,query,links)
                assert "could not be loaded" not in page.locator("#status").inner_text()
            print(engine,"cross-site search passed",flush=True)
        except Exception as e:
            errors.append({"engine":engine,"search_error":str(e)})
        context.close();browser.close()
    # Informational favicon status (does not block the scientific release).
    favicon=request.get("/favicon.ico");print("favicon.ico HTTP",favicon.status,flush=True)
    request.dispose()
(OUT/"report.json").write_text(json.dumps({"checks":rows,"errors":errors,"favicon_status":favicon.status},indent=2))
print(f"Production reflow and beacon markup: {sum(r['pass'] for r in rows)}/{len(rows)} passed; {len(errors)} errors")
if errors: raise SystemExit(1)
