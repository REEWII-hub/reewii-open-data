# -*- coding: utf-8 -*-
"""线上核验 25 个数据页是否渲染出“Shop …”内链块。"""
import os, re, urllib.request

for k in ("HTTPS_PROXY", "HTTP_PROXY", "https_proxy", "http_proxy"):
    os.environ.pop(k, None)
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
PAGES = ["bar-stool-height", "bathroom-vanity-clearance", "bedroom-circulation", "bookshelf-depth-sizes",
         "closet-aisle", "closet-depth-sizes", "coffee-table-sizes", "crib-clearance", "curtain-rod-length",
         "desk-chair-clearance", "dining-chair-pullout", "dining-table-sizes", "doorway-stair-clearance",
         "dresser-clearance", "furniture-clearance-dimensions", "kitchen-island-aisle-width",
         "laundry-clearance", "lighting-placement", "mattress-sizes", "nightstand-height", "rug-sizes",
         "sideboard-depth", "sofa-sizes", "tv-size-viewing-distance", "wall-art-hanging-height"]
ok = 0
for p in PAGES:
    try:
        html = urllib.request.urlopen(urllib.request.Request(
            "https://reewii.com/pages/" + p, headers=UA), timeout=90).read().decode("utf-8", "ignore")
    except Exception as ex:
        print("%-32s ERR %s" % (p, ex))
        continue
    hit = "Shop " in html and "/collections/" in html and "cite-reewii-open-data" in html
    n = len(set(re.findall(r'/collections/([a-z0-9\-]+)', html)))
    ok += 1 if hit else 0
    print("%-32s %6dKB | block %s | distinct /collections/: %d" % (p, len(html) // 1024,
                                                                  "PASS" if hit else "FAIL", n))
print("PASS %d / %d" % (ok, len(PAGES)))
