# -*- coding: utf-8 -*-
"""Rebuild render-site/ from docs/index.html in this repo (self-canonical to onrender)."""
import io, os, re, shutil

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS = os.path.join(ROOT, "docs")
SITE = os.path.join(ROOT, "render-site")
BASE = "https://reewii-open-data.onrender.com/"
DATE = "2026-12-27"

html = io.open(os.path.join(DOCS, "index.html"), encoding="utf-8", newline="").read()
html = re.sub(r'(rel="canonical" href=")[^"]+(")', r"\g<1>" + BASE + r"\g<2>", html)
html = re.sub(r'(property="og:url" content=")[^"]+(")', r"\g<1>" + BASE + r"\g<2>", html)
io.open(os.path.join(SITE, "index.html"), "w", encoding="utf-8", newline="").write(html)
print("render index.html:", len(html), "chars")

for name in ("llms.txt", "robots.txt"):
    src = os.path.join(DOCS, name)
    if os.path.exists(src):
        t = io.open(src, encoding="utf-8").read()
        t = re.sub(r"https://reewii-hub\.github\.io/reewii-open-data/?", BASE, t)
        io.open(os.path.join(SITE, name), "w", encoding="utf-8", newline="").write(t)
        print("render", name, len(t), "chars")

smp = os.path.join(SITE, "sitemap.xml")
if os.path.exists(smp):
    s = io.open(smp, encoding="utf-8").read()
    s = re.sub(r"<loc>[^<]+</loc>", "<loc>%s</loc>" % BASE, s)
    s = re.sub(r"<lastmod>[^<]+</lastmod>", "<lastmod>%s</lastmod>" % DATE, s)
    io.open(smp, "w", encoding="utf-8", newline="").write(s)
    print("render sitemap date:", DATE)

# data files
for f in os.listdir(os.path.join(DOCS, "data")):
    shutil.copy2(os.path.join(DOCS, "data", f), os.path.join(SITE, "data", f))
print("render data files:", len(os.listdir(os.path.join(SITE, "data"))))
