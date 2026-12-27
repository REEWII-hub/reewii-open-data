# -*- coding: utf-8 -*-
"""线上核验 batch31 分片: python scripts\verify_b31_slice.py start end"""
import sys, urllib.request

DOI = "10.5281/zenodo.25243603"
HANDLES = [
 ("glam-buffets-sideboards", "a depth decision before a style one", "num"),
 ("sideboards-and-buffets", "Longer is not better", "num"),
 ("standard-bed-frames", "bought by mattress", "num"),
 ("outdoor-patio-furniture", "with less forgiveness", "num"),
 ("outdoor", "what weather will do to it", "qual"),
 ("garden-decor", "read at two distances", "qual"),
 ("jar-candles", "chosen by how it burns", "qual"),
 ("party-packs", "priced by headcount", "qual"),
 ("balloons", "a volume problem", "qual"),
 ("lanterns", "by the light it throws", "qual"),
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
        print("%-38s %6dKB probe=%s note=%s" % (h[:38], len(html) // 1024, a, b))
    except Exception as ex:
        print("%-38s ERROR %s" % (h[:38], ex))
    sys.stdout.flush()
print("PASS %d/%d (slice %d-%d)" % (ok, e - s, s, e))
