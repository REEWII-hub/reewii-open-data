# -*- coding: utf-8 -*-
"""线上核验 batch46 分片: python scripts\verify_b46_slice.py start end"""
import sys, urllib.request

DOI = "10.5281/zenodo.25243603"
HANDLES = [
 ("bed-blankets", "bought to the mattress width", "num"),
 ("pendants-drops-finials", "set from the tabletop", "num"),
 ("side-tables", "placed off the sofa end", "num"),
 ("lighted-exit-signs", "set to the door it marks", "num"),
 ("dining-and-kitchen-kitchen-pantry", "laid out as a work aisle", "num"),
 ("deck-boxes-and-yard-storage", "bought by what it has to hide", "qual"),
 ("food-preparation-beverage-appliances", "bought by the outlet and the cupboard", "qual"),
 ("spinners", "placed where the wind actually arrives", "qual"),
 ("candleholders-and-lanterns-warmer", "set by the surface it heats", "qual"),
 ("christmas-garlands", "bought by the run it has to cover", "qual"),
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