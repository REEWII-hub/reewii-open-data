# -*- coding: utf-8 -*-
"""线上核验 batch37 分片: python scripts\verify_b37_slice.py start end"""
import sys, urllib.request

DOI = "10.5281/zenodo.25243603"
HANDLES = [
 ("street-area-lighting", "set to the surface under it", "num"),
 ("outdoor-heating-1", "a clearance object", "num"),
 ("furniture-sets", "priced as one thing", "num"),
 ("wall-lights-and-sconces", "by what sits next to it", "qual"),
 ("candles", "by the holder you already own", "qual"),
 ("artificial-plants-and-trees-tree", "by the corner it fills", "qual"),
 ("artificial-plants-and-trees-flower", "one vase at a time", "qual"),
 ("novelty-lamps-lantern", "a mood piece with a job", "qual"),
 ("kitchen-fixtures", "in the order they fail", "qual"),
 ("kitchen-faucets", "by the sink and the hole count", "qual"),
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
        print("%-42s %6dKB probe=%s note=%s" % (h[:42], len(html) // 1024, a, b))
    except Exception as ex:
        print("%-42s ERROR %s" % (h[:42], ex))
    sys.stdout.flush()
print("PASS %d/%d (slice %d-%d)" % (ok, e - s, s, e))
