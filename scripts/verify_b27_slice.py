# -*- coding: utf-8 -*-
"""线上核验 batch27 分片: python scripts\verify_b27_slice.py start end
数字块判据: 探针句 + v2.4.0 + concept DOI 10.5281/zenodo.25243603
定性块判据: 探针句 + "no dataset row"
"""
import sys, urllib.request

DOI = "10.5281/zenodo.25243603"
HANDLES = [
 ("shelf-baskets-1", "sit inside the shelf, not on it", "num"),
 ("led-strip-lights", "behaves like recessed light", "num"),
 ("fiber-optic-lights", "space like a wall wash", "num"),
 ("novelty-and-specialty-lights", "hang at sconce height", "num"),
 ("candleholders-and-lanterns", "bought by flame clearance", "qual"),
 ("tree-storage", "a box problem before it is a decor problem", "qual"),
 ("gift-wrap-storage", "the roll stays horizontal", "qual"),
 ("fall-living-room", "a textile swap", "qual"),
 ("home-decor-accents", "the last layer", "qual"),
 ("holiday-gifts", "a routing problem", "qual"),
]
s = int(sys.argv[1]) if len(sys.argv) > 1 else 0
e = int(sys.argv[2]) if len(sys.argv) > 2 else len(HANDLES)
ok = 0
for h, probe, kind in HANDLES[s:e]:
    try:
        req = urllib.request.Request("https://reewii.com/collections/" + h, headers={"User-Agent": "Mozilla/5.0"})
        html = urllib.request.urlopen(req, timeout=45).read().decode("utf-8", "ignore")
        a = probe in html
        if kind == "num":
            b = ("v2.4.0" in html) and (DOI in html)
        else:
            b = "no dataset row" in html
        ok += 1 if (a and b) else 0
        print("%-30s %5dKB probe=%s note=%s" % (h[:30], len(html) // 1024, a, b))
    except Exception as ex:
        print("%-30s ERROR %s" % (h[:30], ex))
    sys.stdout.flush()
print("PASS %d/%d (slice %d-%d)" % (ok, e - s, s, e))
