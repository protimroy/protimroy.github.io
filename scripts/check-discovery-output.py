#!/usr/bin/env python3
"""Check generated public discovery outputs before publishing."""
import json
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit, unquote
import xml.etree.ElementTree as ET

class Head(HTMLParser):
    def __init__(self, source):
        super().__init__();self.canon=[];self.alternates=[];self.jsonld=0
        self.feed(source)
    def handle_starttag(self, tag, attrs):
        a=dict(attrs)
        if tag=="link" and a.get("rel")=="canonical": self.canon.append(a.get("href"))
        if tag=="link" and a.get("type")=="text/markdown": self.alternates.append(a.get("href"))
        if tag=="script" and a.get("type")=="application/ld+json": self.jsonld+=1

out=Path("build")
cfg=json.loads(Path("publishing.json").read_text())
origin=cfg["origin"].rstrip("/")
prefix=cfg.get("prefix","").rstrip("/")
catalog=json.loads((out/"research.json").read_text())
search=json.loads((out/"search-index.json").read_text())
rows=catalog["pages"]
assert rows, "empty catalog"
urls={r["url"] for r in rows}
assert len(urls)==len(rows)
ns={"s":"http://www.sitemaps.org/schemas/sitemap/0.9"}
sitemap={x.text for x in ET.parse(out/"sitemap.xml").findall(".//s:loc",ns)}
assert sitemap==urls, (sitemap,urls)
assert {r["url"] for r in search["pages"]}==urls
for row in rows:
    url=row["url"]
    u=urlsplit(url)
    assert u.scheme=="https" and u.netloc==urlsplit(origin).netloc and u.path.startswith(prefix+"/"),url
    assert row["markdown"]==url+"index.md",row
    folder=out/unquote(u.path[len(prefix):]).strip("/")
    md=folder/"index.md"
    assert md.is_file() and "Canonical URL: "+url in md.read_text(),url
    h=Head((folder/"index.html").read_text())
    assert h.canon==[url] and h.alternates==[row["markdown"]] and h.jsonld>=1,url
assert all(r.get("text") for r in search["pages"])
assert (out/"llms.txt").is_file()
if cfg.get("full_text"): assert (out/"llms-full.txt").is_file()
if not prefix:
    assert (out/"robots.txt").is_file()
    for item in cfg.get("extra_public_pages",[]): assert origin+item["path"] in urls
    assert "noindex" in (out/"search/index.html").read_text()
    assert (out/"search/search.mjs").is_file()
else:
    assert not (out/"robots.txt").exists()
print("Public output checks passed:",len(rows),"pages")
