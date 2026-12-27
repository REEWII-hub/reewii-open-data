# -*- coding: utf-8 -*-
"""线上核验 batch58 分片: python scripts\verify_b58_slice.py start end"""
import sys, urllib.request

DOI = "10.5281/zenodo.25243603"
HANDLES = [
 ("platform-beds-king", "takes a 76 by 80 in mattress", "num"),
 ("china-cabinets-and-hutches", "adds another wall to the dining room", "num"),
 ("wreaths-garlands-and-swags-swag", "bought by the drop it has to cover", "qual"),
 ("holiday-occ-party", "bought by the room they fill", "qual"),
 ("dried-flowers", "bought by the light they land in", "qual"),
 ("sleeping-bags-and-pads", "bought by the temperature they will meet", "qual"),
 ("blankets-and-throws-weighted", "bought by body weight rather than bed size", "qual"),
 ("wind-chimes-and-bells", "bought by the wall it hangs on", "qual"),
 ("ceiling-fan-light-kits", "bought by the fan already on the ceiling", "qual"),
 ("string-and-led-strip-lights-halloween", "bought by the weather they hang in", "qual"),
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