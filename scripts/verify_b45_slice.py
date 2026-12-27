# -*- coding: utf-8 -*-
"""线上核验 batch45 分片: python scripts\verify_b45_slice.py start end"""
import sys, urllib.request

DOI = "10.5281/zenodo.25243603"
HANDLES = [
 ("outdoor-sets", "bought by the place, not by the table", "num"),
 ("kids-duvet-cover-sets", "bought to the bed under it", "num"),
 ("outdoor-tables", "sized off the paving, not the seat count", "num"),
 ("desks-worksurfaces", "bought to the chair behind it", "num"),
 ("sofa-beds", "bought twice over", "num"),
 ("island-and-billiard-lights", "hung by the counter under it", "num"),
 ("end-and-side-tables-round", "works at sofa arm height", "num"),
 ("figurines", "placed by sightline, not by shelf", "qual"),
 ("pastry-tools-beaters", "bought by the dough and the hand", "qual"),
 ("other-travel-and-luggage", "bought by the trip it serves", "qual"),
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