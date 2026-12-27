# -*- coding: utf-8 -*-
"""线上核验 batch35 分片: python scripts\verify_b35_slice.py start end"""
import sys, urllib.request

DOI = "10.5281/zenodo.25243603"
HANDLES = [
 ("desk-lamps-1", "set by the task plane", "num"),
 ("makeupvanities", "judged like a bathroom lavatory", "num"),
 ("dining-tables-rectangular", "bought by seat count and aisle", "num"),
 ("bedroom-furniture-sets-king", "the widest thing in the room", "num"),
 ("kitchen-islands-and-carts-island", "an aisle problem", "num"),
 ("wall-lights-and-sconces-cat2", "hung to two lines at once", "num"),
 ("desk-lamps", "keep the shadow off the work", "qual"),
 ("artificial-flowers", "read at arm's length", "qual"),
 ("outdoor-torches", "set by the path", "qual"),
 ("canopies-gazebos", "by its anchor and its door", "qual"),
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
