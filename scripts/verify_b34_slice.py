# -*- coding: utf-8 -*-
"""线上核验 batch34 分片: python scripts\verify_b34_slice.py start end"""
import sys, urllib.request

DOI = "10.5281/zenodo.25243603"
HANDLES = [
 ("courtyard-furniture-set-1", "only as good as the walkway it leaves", "num"),
 ("bedroom-furniture-sets-queen", "measured as a bedroom", "num"),
 ("industrial-and-area-lights", "by the ceiling they hang under", "num"),
 ("sideboards-and-buffets-kitchen", "a work surface first", "num"),
 ("glam-bedroom-furniture", "run wide", "num"),
 ("novelty-lamps", "a bedside decision", "num"),
 ("holiday-wreath-storage", "how it is stored", "qual"),
 ("baking-mats-pans", "by the oven, not by the recipe", "qual"),
 ("outdoor-decor", "by the surface it stands on", "qual"),
 ("outdoor-and-garden-sheds-and-structures", "by its door and its floor", "qual"),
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
