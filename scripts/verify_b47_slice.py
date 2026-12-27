# -*- coding: utf-8 -*-
"""线上核验 batch47 分片: python scripts\verify_b47_slice.py start end"""
import sys, urllib.request

DOI = "10.5281/zenodo.25243603"
HANDLES = [
 ("fire-pits", "set like a coffee table you cannot put a tray on", "num"),
 ("clothes-racks", "bought to the floor in front of it", "num"),
 ("storage-cabinets-and-lockers-kitchen", "needs the aisle it eats", "num"),
 ("wreaths-garlands-and-swags-garland", "hangs on the same rule as the art above it", "num"),
 ("blankets-and-throws-electric", "bought as two twin XL halves", "num"),
 ("candlestick-holders", "bought by the flame they will hold", "qual"),
 ("outdoor-cooking", "bought by the fuel and the season", "qual"),
 ("book-lights", "chosen for the page and the sleeper beside it", "qual"),
 ("baking-pastry-utensils", "bought one job at a time", "qual"),
 ("path-and-post-lights-post", "set by the grade it stands in", "qual"),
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