# -*- coding: utf-8 -*-
"""线上核验 batch20 分片: python scripts\\verify_b20_slice.py start end"""
import sys, urllib.request

HANDLES = [
 ("living-room-chairs-and-seating", "31 to 41 in long"),
 ("glam-home-office-desks", "108 in"),
 ("traditional-home-office-furniture", "114 in"),
 ("home-decor-lighting", "54 in at 9 ft"),
 ("wall-mirrors-1", "60 in turning circle"),
 ("lighting-chandeliers-and-pendants", "66 to 72 in"),
 ("boho-bedroom-furniture", "132 by 116 in"),
 ("velvet-sofas", "74 in"),
 ("boho-entryway-furniture", "86 in"),
 ("japandi-bedroom-bench", "18 in minimum"),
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
