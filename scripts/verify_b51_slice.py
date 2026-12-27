# -*- coding: utf-8 -*-
"""线上核验 batch51 分片: python scripts\verify_b51_slice.py start end"""
import sys, urllib.request

DOI = "10.5281/zenodo.25243603"
HANDLES = [
 ("loveseats", "matched to a coffee table by length", "num"),
 ("floor-pillows-and-cushions", "bought by the floor under them", "qual"),
 ("holiday-gift-wrap-storage", "bought by the roll, not by the box", "qual"),
 ("diffusers-and-oils", "bought to the room it scents", "qual"),
 ("jar-candles-holiday", "bought by the burn and the wick", "qual"),
 ("dried-and-preserved-flowers", "bought by the vase they will stand in", "qual"),
 ("rolling-pins", "bought by the dough and the wrist", "qual"),
 ("ornament-storage", "bought by the ornament", "qual"),
 ("baking-parchment", "bought by the pan and the heat", "qual"),
 ("baking-cups", "bought by the tin they fill", "qual"),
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