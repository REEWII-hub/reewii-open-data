# -*- coding: utf-8 -*-
"""线上核验 batch52 分片: python scripts\verify_b52_slice.py start end"""
import sys, urllib.request

DOI = "10.5281/zenodo.25243603"
HANDLES = [
 ("modern-bedroom-furniture", "bought to the aisles it needs", "num"),
 ("standard-bed-frames-panel", "measured with the mattress in it", "num"),
 ("clothes-drying-racks", "bought to the floor in front of it", "num"),
 ("salt-lamps", "chosen for the light it makes", "qual"),
 ("scented-candles-home-fragrance", "bought by the room volume and the season", "qual"),
 ("umbrellas-shades", "bought for the wind it will meet", "qual"),
 ("balloons-letter", "bought by the word and the wall", "qual"),
 ("quilts-sets", "bought by the bed and the season", "qual"),
 ("cooling-racks", "bought by the oven and the counter", "qual"),
 ("camping-pillows", "bought by the night it has to survive", "qual"),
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