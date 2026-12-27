# -*- coding: utf-8 -*-
"""确认 Shopify sitemap 里被改页面的 lastmod 已更新（pages sitemap）。"""
import os
import re
import urllib.request

for k in ("HTTPS_PROXY", "HTTP_PROXY", "https_proxy", "http_proxy"):
    os.environ.pop(k, None)
UA = {"User-Agent": "Mozilla/5.0", "Cache-Control": "no-cache"}

idx = urllib.request.urlopen(urllib.request.Request(
    "https://reewii.com/sitemap.xml", headers=UA), timeout=60).read().decode()
pages_map = re.findall(r"<loc>(https://reewii\.com/sitemap_pages[^<]*)</loc>", idx)
print("pages sitemap:", pages_map)
if not pages_map:
    raise SystemExit("no pages sitemap found")

xml = urllib.request.urlopen(urllib.request.Request(pages_map[0], headers=UA), timeout=60).read().decode()
targets = ["cite-reewii-open-data", "open-data-changelog", "mattress-sizes", "sofa-sizes",
           "furniture-clearance-dimensions", "lighting-placement"]
for t in targets:
    m = re.search(r"<loc>[^<]*%s</loc>\s*<lastmod>([^<]+)</lastmod>" % re.escape(t), xml)
    print("%-32s lastmod=%s" % (t, m.group(1) if m else "NOT FOUND"))
