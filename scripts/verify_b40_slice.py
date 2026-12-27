# -*- coding: utf-8 -*-
"""线上核验 batch40 分片: python scripts\verify_b40_slice.py start end"""
import sys, urllib.request

DOI = "10.5281/zenodo.25243603"
HANDLES = [
 ("standard-bed-frames-upholstered", "sized from the mattress it holds", "num"),
 ("comforter-sets", "bought one size wider than the bed", "num"),
 ("ottomans", "takes the coffee table slot", "num"),
 ("paper-lanterns", "hung to the walkway rule", "num"),
 ("party-packs-and-favors", "priced by the head", "qual"),
 ("party-headwear", "sized by the crown and worn", "qual"),
 ("jar-candles-gift", "chosen by the room it will burn in", "qual"),
 ("storage-shed", "bought by the footprint", "qual"),
 ("fall-decor-20-50", "bought for a season", "qual"),
 ("boho-home-furniture", "chosen for the room it has to move through", "qual"),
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
        print("%-40s %6dKB probe=%s note=%s" % (h[:40], len(html) // 1024, a, b))
    except Exception as ex:
        print("%-40s ERROR %s" % (h[:40], ex))
    sys.stdout.flush()
print("PASS %d/%d (slice %d-%d)" % (ok, e - s, s, e))
