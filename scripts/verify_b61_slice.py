# -*- coding: utf-8 -*-
"""线上核验 batch61 分片: python scripts\verify_b61_slice.py start end"""
import sys, urllib.request

DOI = "10.5281/zenodo.25243603"
HANDLES = [
 ("mid-century-modern-living-room-furniture", "built on a low sofa", "num"),
 ("farmhouse-living-room-furniture", "sized around the coffee table", "num"),
 ("contemporary-living-room-furniture", "start at the screen", "num"),
 ("japandi-home-furniture", "asks for less and fits it better", "num"),
 ("industrial-dining-room-furniture", "planned per seat", "num"),
 ("farmhouse-dining-room-furniture", "judged at the wall", "num"),
 ("contemporary-bedroom-furniture", "measured from the bed", "num"),
 ("farmhouse-bedroom-furniture", "need room to open", "num"),
 ("mid-century-modern-bedroom-furniture", "sit low", "num"),
 ("farmhouse-kitchen-furniture", "set by the aisle", "num"),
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
        print("%-46s %6dKB probe=%s note=%s" % (h[:46], len(html) // 1024, a, b))
    except Exception as ex:
        print("%-46s ERROR %s" % (h[:46], ex))
    sys.stdout.flush()
print("PASS %d/%d (slice %d-%d)" % (ok, e - s, s, e))