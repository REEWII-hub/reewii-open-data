# -*- coding: utf-8 -*-
"""线上核验 batch53 分片: python scripts\verify_b53_slice.py start end"""
import sys, urllib.request

DOI = "10.5281/zenodo.25243603"
HANDLES = [
 ("kids-comforter-sets", "cut for the mattress, not for the bed", "num"),
 ("boho-dining-room-furniture", "planned from the table out", "num"),
 ("lamp-shades", "bought by the lamp it tops", "qual"),
 ("vases", "bought by the stems it has to hold", "qual"),
 ("liquid-motion-lamps", "bought for a desk rather than a nursery", "qual"),
 ("drying-racks", "bought by the load it takes", "qual"),
 ("wall-decor", "bought by the wall it lands on", "qual"),
 ("step-lights", "bought by the stair they mark", "qual"),
 ("garden-pots-planters", "bought by the plant and the season", "qual"),
 ("decorative-lighting-projectors", "bought for the surface it hits", "qual"),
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