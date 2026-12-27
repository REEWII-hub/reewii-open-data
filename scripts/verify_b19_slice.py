# -*- coding: utf-8 -*-
"""线上核验 batch19 分片: python scripts\\verify_b19_slice.py start end"""
import sys, urllib.request

HANDLES = [
 ("storage-bench", "36 in of clear route"),
 ("vanity-dresser-mirrors", "28 to 36 in apart"),
 ("wall-mirrors", "no more than 4 in"),
 ("modern-coffee-tables", "42 in seat depth"),
 ("modern-living-room-furniture", "14 in minimum"),
 ("comforter-and-bedding-sets-queen", "124 by 119 in"),
 ("traditional-storage-cabinets", "16 in deep and 34 in high"),
 ("cushions-throws", "110 in deep"),
 ("bath-accessories", "27 in knee space"),
 ("japandi-dining-room-furniture", "144 by 108 in"),
]
s = int(sys.argv[1]) if len(sys.argv) > 1 else 0
e = int(sys.argv[2]) if len(sys.argv) > 2 else len(HANDLES)
ok = 0
for h, probe in HANDLES[s:e]:
    try:
        req = urllib.request.Request("https://reewii.com/collections/" + h, headers={"User-Agent": "Mozilla/5.0"})
        html = urllib.request.urlopen(req, timeout=45).read().decode("utf-8", "ignore")
        a = probe in html
        b = "v2.4.0" in html
        c = "10.5281/zenodo.25243603" in html
        ok += 1 if (a and b and c) else 0
        print("%-38s %5dKB probe=%s v240=%s doi=%s" % (h[:38], len(html) // 1024, a, b, c))
    except Exception as ex:
        print("%-38s ERROR %s" % (h[:38], ex))
    sys.stdout.flush()
print("PASS %d/%d (slice %d-%d)" % (ok, e - s, s, e))
