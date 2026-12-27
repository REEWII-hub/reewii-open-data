# -*- coding: utf-8 -*-
"""线上核验 batch18 分片: python scripts\\verify_b18_slice.py start end"""
import re, sys, urllib.request

HANDLES = [
 ("rugs-and-carpet", "100 by 56"),
 ("bedding-and-textiles-rugs-and-flooring", "96 by 104"),
 ("l-shaped-sofas", "136 by 108"),
 ("curtains-and-blinds", "144 in of panel"),
 ("curtains-rods", "192 in of panel"),
 ("tv-stands", "106 in from the sofa"),
 ("tv-entertainment-furniture", "43.6 in wide"),
 ("japandi-television-stands", "37.5 in wide"),
 ("youth-kids-baby-furniture", "28 by 52 in"),
 ("sofas-and-loveseats", "36 in of passable width"),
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
