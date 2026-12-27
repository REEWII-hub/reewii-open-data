# -*- coding: utf-8 -*-
"""线上核验 batch63 分片: python scripts\verify_b63_slice.py start end"""
import sys, urllib.request

DOI = "10.5281/zenodo.25243603"
HANDLES = [
 ("dining-room-lighting", "hangs 30 in above the tabletop", "num"),
 ("billiard-pool-table-lights", "bought by the table they must cover", "qual"),
 ("patio-seating", "bought by the surface it stands on", "qual"),
 ("minimalist-dining-room-furniture", "bought by subtraction", "qual"),
 ("industrial-and-area-lights-bay", "bought by the ceiling they work under", "qual"),
 ("tableware-and-serveware", "bought by the table it lands on", "qual"),
 ("water-fountains", "bought by the sound you want", "qual"),
 ("cooking-torches", "bought by the hand that fills it", "qual"),
 ("strobe-lights", "bought by the room it will run in", "qual"),
 ("outdoor-and-garden-umbrellas-and-shade", "bought by the sun path across the day", "qual"),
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
        print("%-46s %6dKB probe=%s note=%s" % (h[:46], len(html) // 1024, a, b))
    except Exception as ex:
        print("%-46s ERROR %s" % (h[:46], ex))
    sys.stdout.flush()
print("PASS %d/%d (slice %d-%d)" % (ok, e - s, s, e))