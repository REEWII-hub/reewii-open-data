# -*- coding: utf-8 -*-
"""确认数据页 / 集合页可用的内链目标。"""
import os, urllib.request

for k in ("HTTPS_PROXY", "HTTP_PROXY", "https_proxy", "http_proxy"):
    os.environ.pop(k, None)
UA = {"User-Agent": "Mozilla/5.0"}
pages = ["open-data", "mattress-sizes", "lighting-placement", "sofa-seat-room", "coffee-table-room",
         "dining-table-room", "kitchen-island-aisle", "bathroom-vanity-clearance", "desk-chair-clearance",
         "closet-depth", "rug-size-room", "wall-art-height", "tv-viewing-distance", "furniture-clearances",
         "bedroom-circulation", "dresser-clearance", "nightstand-height", "bookshelf-depth",
         "sideboard-depth", "laundry-clearance", "doorway-clearance", "curtain-rod-length",
         "bar-stool-height", "crib-clearance", "wardrobe-closet-depth"]
for p in pages:
    try:
        r = urllib.request.urlopen(urllib.request.Request("https://reewii.com/pages/" + p, headers=UA), timeout=60)
        print("%-28s %s %6dKB" % (p, r.status, len(r.read()) // 1024))
    except Exception as ex:
        print("%-28s ERR %s" % (p, ex))
