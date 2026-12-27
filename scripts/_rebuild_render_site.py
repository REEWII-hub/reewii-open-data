# -*- coding: utf-8 -*-
"""重建 render-site/：以 docs/index.html 为源，canonical 指 onrender，同步 data/ 与 llms.txt。

Render 静态站从本仓库 render-site/ 目录发布，之前它停在 24/275 的旧快照。
"""
import io
import os
import re
import shutil

REPO = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\_tmp_gh_repo"
DOCS = os.path.join(REPO, "docs")
SITE = os.path.join(REPO, "render-site")
BASE = "https://reewii-open-data.onrender.com/"

html = io.open(os.path.join(DOCS, "index.html"), encoding="utf-8", newline="").read()

# canonical / og:url 指本站
html = re.sub(r'(rel="canonical" href=")[^"]+(")', r"\g<1>" + BASE + r"\g<2>", html)
html = re.sub(r'(property="og:url" content=")[^"]+(")', r"\g<1>" + BASE + r"\g<2>", html)
io.open(os.path.join(SITE, "index.html"), "w", encoding="utf-8", newline="").write(html)

# llms.txt / sitemap：把 docs 侧的站点地址换成 onrender
for name in ("llms.txt",):
    src = os.path.join(DOCS, name)
    if os.path.exists(src):
        t = io.open(src, encoding="utf-8").read()
        t = re.sub(r"https://reewii-hub\.github\.io/reewii-open-data/?", BASE, t)
        io.open(os.path.join(SITE, name), "w", encoding="utf-8", newline="").write(t)
        print("llms.txt bytes:", len(t))

sm = os.path.join(SITE, "sitemap.xml")
if os.path.exists(sm):
    s = io.open(sm, encoding="utf-8").read()
    s = re.sub(r"<loc>[^<]+</loc>", "<loc>%s</loc>" % BASE, s)
    s = re.sub(r"<lastmod>[^<]+</lastmod>", "<lastmod>2026-12-25</lastmod>", s)
    io.open(sm, "w", encoding="utf-8", newline="").write(s)

# data/*.csv 对齐真值目录
src_data = os.path.join(REPO, "data")
dst_data = os.path.join(SITE, "data")
os.makedirs(dst_data, exist_ok=True)
n = 0
for f in sorted(os.listdir(dst_data)):
    if f.endswith(".csv"):
        if os.path.exists(os.path.join(src_data, f)):
            shutil.copyfile(os.path.join(src_data, f), os.path.join(dst_data, f))
            n += 1
csvs = [f for f in os.listdir(dst_data) if f.endswith(".csv")]
print("csv refreshed:", n, "total:", len(csvs))

h = io.open(os.path.join(SITE, "index.html"), encoding="utf-8").read()
print("li:", h.count("<li><a href="), "| lighting:", "lighting-placement" in h,
      "| stale:", len(re.findall(r"24 tables|275 rows|422 columns|25290889|v2\.2\.0", h)),
      "| canonical:", re.search(r'rel="canonical" href="([^"]+)"', h).group(1))
