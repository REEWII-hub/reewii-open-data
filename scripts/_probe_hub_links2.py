# -*- coding: utf-8 -*-
"""探针第二批候选内链（FAQ 里准备引用的）。"""
import urllib.request

OP = urllib.request.build_opener(urllib.request.ProxyHandler({}))
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120 Safari/537.36", "Cache-Control": "no-cache"}
LINKS = ["/pages/contact", "/pages/about", "/pages/size-guide", "/pages/wall-art-hanging-height",
         "/pages/curtain-rod-length", "/pages/coffee-table-sizes", "/pages/kitchen-island-aisle-width",
         "/pages/closet-aisle", "/pages/closet-depth-sizes", "/pages/bathroom-vanity-clearance",
         "/pages/bar-stool-height", "/pages/sideboard-depth", "/pages/doorway-stair-clearance",
         "/pages/crib-clearance", "/pages/laundry-clearance", "/pages/tv-size-viewing-distance",
         "/collections/sofas", "/collections/lighting", "/collections/decor", "/collections/kids",
         "/collections/storage", "/collections/chairs", "/collections/tables", "/collections/bed-frames",
         "/collections/dining-room", "/collections/bedding-bath", "/pages/interior-design-service",
         "/pages/buying-guide"]
bad = []
for l in LINKS:
    try:
        r = OP.open(urllib.request.Request("https://reewii.com" + l, headers=UA), timeout=60)
        code = r.getcode()
        r.read(2000)
    except urllib.error.HTTPError as e:
        code = e.code
    except Exception as e:
        code = "ERR"
    if code != 200:
        bad.append((l, code))
    print("%-46s %s" % (l, code if code != 200 else "OK"))
print("\nbad:", bad)
