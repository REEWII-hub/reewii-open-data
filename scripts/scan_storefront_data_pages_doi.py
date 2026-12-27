# -*- coding: utf-8 -*-
"""扫描 reewii.com 25 个数据表页 + 关键页面的 Harvard Dataverse 残留（直连，不走代理）。"""
import os
import urllib.request

for k in ("HTTPS_PROXY", "HTTP_PROXY", "https_proxy", "http_proxy", "ALL_PROXY", "all_proxy"):
    os.environ.pop(k, None)
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)", "Cache-Control": "no-cache"}

PAGES = [
    "bar-stool-height", "bathroom-vanity-clearance", "bedroom-circulation", "bookshelf-depth-sizes",
    "closet-aisle", "coffee-table-sizes", "crib-clearance", "curtain-rod-length",
    "desk-chair-clearance", "dining-chair-pullout", "dining-table-sizes", "doorway-stair-clearance",
    "dresser-clearance", "furniture-clearance-dimensions", "kitchen-island-aisle-width",
    "laundry-clearance", "lighting-placement", "mattress-sizes", "nightstand-height", "rug-sizes",
    "sideboard-depth", "sofa-sizes", "tv-size-viewing-distance", "wall-art-hanging-height",
    "closet-depth-sizes", "open-data", "cite-reewii-open-data", "open-data-changelog",
]

bad = 0
for h in PAGES:
    u = "https://reewii.com/pages/%s?v=dv1" % h
    try:
        html = urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=90).read().decode("utf-8", "ignore")
    except Exception as e:
        print("%-32s ERR %s" % (h, str(e)[:40]))
        continue
    n = html.lower().count("10.7910")
    z = html.count("zenodo")
    if n:
        bad += 1
    print("%-32s %5dKB  dv=%-2d zenodo=%-3d %s" % (h, len(html) // 1024, n, z, "STALE" if n else "ok"))
print("stale pages:", bad, "/", len(PAGES))
