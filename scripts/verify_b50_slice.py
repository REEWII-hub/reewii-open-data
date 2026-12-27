# -*- coding: utf-8 -*-
"""线上核验 batch50 分片: python scripts\verify_b50_slice.py start end"""
import sys, urllib.request

DOI = "10.5281/zenodo.25243603"
HANDLES = [
 ("bar-and-bistro-tables", "bought with its stools", "num"),
 ("bar-serving-carts", "bought to the aisle it rolls through", "num"),
 ("sideboards-and-buffets-brown", "bought to the walkway in front of it", "num"),
 ("christmas-swags", "bought by the drop it has to make", "qual"),
 ("home-d-cor-figurines-and-sculptures", "bought by the light in the room", "qual"),
 ("dried-preserved-flora", "bought by the air where they stand", "qual"),
 ("holiday-napkins", "bought by the wash they will get", "qual"),
 ("christmas-ball-ornaments", "bought by the tree they hang on", "qual"),
 ("candles-flameless", "bought by the room they have to fool", "qual"),
 ("blankets-and-throws-throw", "bought by the chair it lives on", "qual"),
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