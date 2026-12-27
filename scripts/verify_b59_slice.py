# -*- coding: utf-8 -*-
"""线上核验 batch59 分片: python scripts\verify_b59_slice.py start end"""
import sys, urllib.request

DOI = "10.5281/zenodo.25243603"
HANDLES = [
 ("platform-beds-twin", "in a 110 by 111 in footprint", "num"),
 ("platform-beds-full", "takes a 54 by 75 in mattress", "num"),
 ("modern-dining-room-furniture", "A 60 in round seats six", "num"),
 ("rustic-end-tables", "bought by the sofa arm it sits beside", "qual"),
 ("holiday-for-him", "bought by the shelf they end up on", "qual"),
 ("disposable-cookware", "bought by the oven it goes into", "qual"),
 ("cleaning-supplies", "bought by the surface and the store", "qual"),
 ("canvas-art-prints", "bought by the wall behind it", "qual"),
 ("umbrella-lights", "bought by the canopy they clip to", "qual"),
 ("throw-pillow-insert", "bought by the cover", "qual"),
]
s = int(sys.argv[1]) if len(sys.argv) > 1 else 0
e = int(sys.argv[2]) if len(sys.argv) > 2 else len(HANDLES)
ok = 0
for h, probe, kind in HANDLES[s:e]:
    try:
        req = urllib.request.Request("https://reewii.com/collections/" + h, headers={"User-Agent": "Mozilla/5.0"})
        html = urllib.request.urlopen(req, timeout=60).read().decode("utf-8", "ignore")
        a = probe in html
        b = (("v2.4.0" in html) and (DOI in html)) if kind == "num" else ("no dataset row" in html)
        ok += 1 if (a and b) else 0
        print("%-44s %6dKB probe=%s note=%s" % (h[:44], len(html) // 1024, a, b))
    except Exception as ex:
        print("%-44s ERROR %s" % (h[:44], ex))
    sys.stdout.flush()
print("PASS %d/%d (slice %d-%d)" % (ok, e - s, s, e))