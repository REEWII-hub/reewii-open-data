# -*- coding: utf-8 -*-
"""线上核验 batch54 分片: python scripts\verify_b54_slice.py start end"""
import sys, urllib.request

DOI = "10.5281/zenodo.25243603"
HANDLES = [
 ("drawers", "A chest of drawers wants 18 to 20 in of depth", "num"),
 ("home-improvement", "Most home improvement starts at the opening", "num"),
 ("bathroom-storage", "bought by the wall it must fit", "qual"),
 ("bath-mats", "bought by the floor it covers", "qual"),
 ("boho-floor-lamp", "bought by the corner it fills", "qual"),
 ("ornaments-ball", "bought by the tree it hangs on", "qual"),
 ("wind-chimes-and-bells-spinner", "bought by the exposure it hangs in", "qual"),
 ("wearable-blankets-kids", "bought by the room temperature", "qual"),
 ("wall-art-decals", "bought by the paint under them", "qual"),
 ("holiday-table-runners-centerpieces", "bought by the table they dress", "qual"),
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