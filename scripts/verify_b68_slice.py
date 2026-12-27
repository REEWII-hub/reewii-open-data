# -*- coding: utf-8 -*-
"""线上核验 batch 68 分片：python scripts\verify_b68_slice.py start end"""
import os, sys, urllib.request

for k in ("HTTPS_PROXY", "HTTP_PROXY", "https_proxy", "http_proxy"):
    os.environ.pop(k, None)

BLOCKS = [
 ("bedroom-wardrobes-and-storage", "clear interior depth on the rod", "num"),
 ("industrial-living-room-furniture", "Industrial living room pieces", "qual"),
 ("traditional-dining-room-tables", "A traditional dining table", "qual"),
 ("string-and-led-strip-lights-outdoor", "Outdoor string lights", "qual"),
 ("shelf-baskets", "Shelf baskets are bought", "qual"),
 ("recliners-massage-chairs", "A recliner is bought by the wall", "qual"),
 ("other-games-and-recreation", "Games and recreation pieces", "qual"),
 ("living-room-accent-and-misc", "Living room accents", "qual"),
 ("japandi-dining-room-tables", "A Japandi dining table", "qual"),
 ("gazebos", "A gazebo is bought by the ground", "qual"),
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
