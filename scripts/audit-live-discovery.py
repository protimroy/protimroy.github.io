#!/usr/bin/env python3
"""Live discovery audit. No account credentials; does not impersonate verified AI crawlers."""
import json
from html.parser import HTMLParser
from urllib.request import Request, urlopen
from urllib.parse import urlsplit
import xml.etree.ElementTree as ET

BASE="https://www.protimroy.com"
def get(url):
    with urlopen(Request(url, headers={"User-Agent":"ProtimroySiteAudit/1.0"}),timeout=20) as r:
        assert r.status==200,(url,r.status)
        assert urlsplit(r.geturl()).netloc==urlsplit(BASE).netloc,(url,r.geturl())
        return r.read().decode("utf-8")
class Tags(HTMLParser):
    def __init__(self, text):
        super().__init__(); self.canonical=[];self.alternate=[];self.feed(text)
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if tag=="link" and a.get("rel")=="canonical":self.canonical.append(a.get("href"))
        if tag=="link" and a.get("type")=="text/markdown":self.alternate.append(a.get("href"))
robots=get(BASE+"/robots.txt")
assert "User-agent: *" in robots and "Allow: /" in robots
for prefix in ("","/pro-log","/engineering-log"):
    site=BASE+prefix+"/"
    assert "Sitemap: "+site+"sitemap.xml" in robots
    pages=json.loads(get(site+"research.json"))["pages"]
    search=json.loads(get(site+"search-index.json"))["pages"]
    ns={"s":"http://www.sitemaps.org/schemas/sitemap/0.9"}
    urls={x.text for x in ET.fromstring(get(site+"sitemap.xml")).findall(".//s:loc",ns)}
    assert urls=={x["url"] for x in pages}=={x["url"] for x in search},site
    assert get(site+"llms.txt").startswith("# ")
    assert get(site+"llms-full.txt").startswith("# ")
    for p in pages:
        h=Tags(get(p["url"]))
        assert h.canonical==[p["url"]] and h.alternate==[p["markdown"]],p["url"]
        assert "Canonical URL: "+p["url"] in get(p["markdown"]),p["markdown"]
    print(site,len(pages),"public pages verified")
assert "Farout LLMs" in get(BASE+"/farout-llms/index.md")
assert "search.mjs" in get(BASE+"/search/")
print("Live discovery audit passed. This does not verify actual AI crawler activity, model training, Google indexing or analytics.")
