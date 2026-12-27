# -*- coding: utf-8 -*-
"""线上核验 batch65 分片: python scripts\verify_b65_slice.py start end"""
import sys, urllib.request

DOI = "10.5281/zenodo.25243603"
HANDLES = [
 ("modern-small-space-furniture", "bought by the turning circle", "num"),
 ("home-organisation", "starts at the hanging run", "num"),
 ("statues-sculptures", "bought by the plinth it stands on", "qual"),
 ("holiday-tree-care", "bought by the water it takes", "qual"),
 ("cookie-cutters", "bought by the dough they cut", "qual"),
 ("tiki-torches", "bought by the wind and the fuel", "qual"),
 ("rustic-living-room-furniture", "bought by the grain and the wear", "qual"),
 ("round-mirrors", "bought by the wall it centres on", "qual"),
 ("path-and-post-lights-umbrella", "bought by the fixture they attach to", "qual"),
 ("cookie-stamps", "bought by the dough it presses", "qual"),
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