# -*- coding: utf-8 -*-
"""线上核验 batch38 分片: python scripts\verify_b38_slice.py start end"""
import sys, urllib.request

DOI = "10.5281/zenodo.25243603"
HANDLES = [
 ("close-to-ceiling-lights-cat2", "by the ceiling it clears", "num"),
 ("restaurantkitchen-set", "bought as a pair of numbers", "num"),
 ("small-kitchen-appliances", "needs the door zone", "num"),
 ("holiday-string-lights", "same lines as any exterior light", "num"),
 ("automotive-lighting", "by the beam pattern", "qual"),
 ("outdoor-and-garden-garden-and-planters", "by its weight when full", "qual"),
 ("rolling-pins-baking-tools", "chosen by the dough", "qual"),
 ("headwear", "sized by the crown", "qual"),
 ("cookware-accessories", "bought after the pan", "qual"),
 ("banners-and-streamers", "placed by the air", "qual"),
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
