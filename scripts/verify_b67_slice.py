# -*- coding: utf-8 -*-
"""线上核验 batch 67 分片：python scripts\verify_b67_slice.py start end"""
import os, sys, urllib.request

for k in ("HTTPS_PROXY", "HTTP_PROXY", "https_proxy", "http_proxy"):
    os.environ.pop(k, None)

BLOCKS = [
 ("outdoor-sofas", "outdoor loveseat runs about", "num"),
 ("canning", "Canning gear is bought", "qual"),
 ("office-storage-ornament", "An office storage ornament", "qual"),
 ("vases-jars", "Vases and jars are bought", "qual"),
 ("rustic-home-furniture", "Rustic home furniture", "qual"),
 ("industrial-home-furniture", "Industrial home furniture", "qual"),
 ("cake-rings", "A cake ring is bought", "qual"),
 ("blenders", "A blender is bought by the counter", "qual"),
 ("refined-living", "Refined living pieces", "qual"),
 ("living-chairs", "A living chair is bought", "qual"),
]
s = int(sys.argv[1]) if len(sys.argv) > 1 else 0
e = int(sys.argv[2]) if len(sys.argv) > 2 else 5
for h, probe, kind in BLOCKS[s:e]:
    try:
        html = urllib.request.urlopen(urllib.request.Request(
            "https://reewii.com/collections/" + h, headers={"User-Agent": "Mozilla/5.0"}),
            timeout=120).read().decode("utf-8", "ignore")
    except Exception as ex:
        print("FAIL %-40s fetch %s" % (h, ex))
        continue
    ok = probe.lower() in html.lower()
    note = ("v2.4.0" in html and "10.5281/zenodo.25243603" in html) if kind == "num" else ("no dataset row" in html)
    print("%-6s %-40s %6dKB probe=%s note=%s" % ("PASS" if (ok and note) else "FAIL", h, len(html) // 1024, ok, note))
