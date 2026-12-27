# -*- coding: utf-8 -*-
"""线上核验 batch29 分片: python scripts\verify_b29_slice.py start end"""
import sys, urllib.request

DOI = "10.5281/zenodo.25243603"
HANDLES = [
 ("storage-cabinets-and-lockers-entryway", "eats the route", "num"),
 ("hallway-lighting", "placed by eye line", "num"),
 ("laundry-baskets", "the floor the machine door already claims", "num"),
 ("bath-and-laundry-bathroom-storage", "if the floor rule survives", "num"),
 ("rustic-coffee-table", "Distance, not width", "num"),
 ("glam-entryway-tables", "a wall object before it is furniture", "num"),
 ("fall-decor-under-20", "replaced, not stored", "qual"),
 ("electric-blankets", "cord length", "qual"),
 ("photo-albums", "the shelf it will live on", "qual"),
 ("christmas-stocking-holders", "a weight problem", "qual"),
]
s = int(sys.argv[1]) if len(sys.argv) > 1 else 0
e = int(sys.argv[2]) if len(sys.argv) > 2 else len(HANDLES)
ok = 0
for h, probe, kind in HANDLES[s:e]:
    try:
        req = urllib.request.Request("https://reewii.com/collections/" + h, headers={"User-Agent": "Mozilla/5.0"})
        html = urllib.request.urlopen(req, timeout=45).read().decode("utf-8", "ignore")
        a = probe in html
        b = (("v2.4.0" in html) and (DOI in html)) if kind == "num" else ("no dataset row" in html)
        ok += 1 if (a and b) else 0
        print("%-38s %5dKB probe=%s note=%s" % (h[:38], len(html) // 1024, a, b))
    except Exception as ex:
        print("%-38s ERROR %s" % (h[:38], ex))
    sys.stdout.flush()
print("PASS %d/%d (slice %d-%d)" % (ok, e - s, s, e))
