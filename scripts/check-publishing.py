#!/usr/bin/env python3
"""Build disposable fixtures; never modify the production build or source pages."""
import argparse
from html.parser import HTMLParser
from pathlib import Path
import shutil
import subprocess
import tempfile
from urllib.parse import urlsplit, unquote

ROOT = Path(__file__).resolve().parents[1]

class Document(HTMLParser):
    def __init__(self, text):
        super().__init__(convert_charrefs=True)
        self.tags = []
        self.feed(text)
    def handle_starttag(self, tag, attrs):
        self.tags.append((tag, dict(attrs)))
    def values(self, tag, attr):
        return [a[attr] for t, a in self.tags if t == tag and attr in a]

def check(path, out, prefix, markdown_tables):
    s = path.read_text(encoding="utf-8")
    d = Document(s)
    assert sum(a.get("id") == "content" for _, a in d.tags) == 1, f"{path}: content root"
    assert "katex.min.css" in s and "auto-render.min.js" in s, f"{path}: math assets"
    assert "highlight.min.js" in s, f"{path}: code assets"
    assert any(t == "th" and a.get("scope") == "col" for t, a in d.tags), f"{path}: semantic table"
    if markdown_tables:
        assert any(t == "table" and a.get("class") == "goku-data-table" for t, a in d.tags), f"{path}: Markdown table"
        assert any(t == "th" and a.get("style") == "text-align:right" for t, a in d.tags), f"{path}: alignment"
    for tag, attr, name in [("img", "src", "publishing-smoke"), ("link", "href", "scientific-publishing")]:
        links = [u for u in d.values(tag, attr) if name in u]
        assert links, f"{path}: missing {name}"
        for link in links:
            u = unquote(urlsplit(link).path)
            assert u.startswith(prefix + "/assets/"), f"{path}: wrong asset prefix: {u}"
            assert (out / u[len(prefix):].lstrip("/")).is_file(), f"{path}: missing asset: {u}"
    assert any("publishing-smoke-control" in a.get("class", "") for _, a in d.tags), f"{path}: interactive component"
    scripts = [urlsplit(u).path for u in d.values("script", "src") if urlsplit(u).path.endswith("/component.js")]
    assert scripts and any("publishing-smoke-script" in (out / u[len(prefix):].lstrip("/")).read_text() for u in scripts), f"{path}: client script bundle"
    assert "{{asset " not in s and "{{& page_assets" not in s, f"{path}: unresolved template"
    print("PASS", path.relative_to(out))

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--zig", default="zig")
    p.add_argument("--expect-markdown-tables", action="store_true")
    a = p.parse_args()
    prefix = {"pro-log": "/pro-log", "engineering-log": "/engineering-log"}.get(ROOT.name)
    # Directory names can differ (e.g. a git worktree), so infer from build.zig.
    build = (ROOT / "build.zig").read_text()
    prefix = "/pro-log" if '"/pro-log"' in build else "/engineering-log" if '"/engineering-log"' in build else ""
    with tempfile.TemporaryDirectory(prefix="goku-publishing-") as tmp:
        w = Path(tmp)
        for name in ("build.zig", "build.zig.zon"):
            shutil.copy2(ROOT / name, w / name)
        for name in ("pages", "templates", "components", "assets", "static", "themes"):
            if (ROOT / name).is_dir():
                shutil.copytree(ROOT / name, w / name)
        for name in ("pages", "components", "assets"):
            (w / name).mkdir(exist_ok=True)
        (w / "assets/publishing-smoke.svg").write_text('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 40 20"><path d="M0 20 L40 0" stroke="black"/></svg>')
        (w / "components/publishing-smoke.js").write_text("""export const render = () => '<button class="publishing-smoke-control">Test</button>';
export const script = "/* publishing-smoke-script */ document.querySelectorAll('.publishing-smoke-control').forEach(function(b){b.onclick=function(){b.textContent='Passed';};});";
""")
        templates = ["page.html"]
        if (w / "templates/article.html").is_file():
            templates.append("article.html")
        for template in templates:
            slug = "publishing-smoke-" + template.split(".")[0]
            body = f"""---
slug: /{slug}
title: Publishing smoke fixture
template: {template}
allow_html: true
---

A formula $x^2 + y^2$.

$$
x+y=z
$$

```python
print(42)
```

<div class="scientific-table-scroll" role="region" aria-label="Test table" tabindex="0">
<table class="scientific-data-table"><thead><tr><th scope="col">Value</th></tr></thead><tbody><tr><td>42</td></tr></tbody></table>
</div>

<figure class="scientific-figure">
<img src="{{{{asset publishing-smoke.svg}}}}" alt="A diagonal test line">
<figcaption>Test image.</figcaption>
</figure>

:::interactive publishing-smoke.js Test control
This is a smoke fixture.
:::
"""
            if a.expect_markdown_tables:
                body += "\n| Name | Value |\n| :--- | ---: |\n| Example | 42 |\n"
            (w / "pages" / (slug + ".md")).write_text(body, encoding="utf-8")
        subprocess.run([a.zig, "build", "site"], cwd=w, check=True)
        out = w / "build"
        for template in templates:
            slug = "publishing-smoke-" + template.split(".")[0]
            check(out / slug / "index.html", out, prefix, a.expect_markdown_tables)
    print("Static publishing contract passed. Browser rendering/playback not tested.")

if __name__ == "__main__":
    main()
