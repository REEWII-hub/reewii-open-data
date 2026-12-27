# -*- coding: utf-8 -*-
"""线上核验 batch48 分片: python scripts\verify_b48_slice.py start end"""
import sys, urllib.request

DOI = "10.5281/zenodo.25243603"
HANDLES = [
 ("black-light-fixtures", "hung where a sconce would go", "num"),
 ("standard-bed-frames-kids", "bought to the room around it", "num"),
 ("tabletop-lighting", "set by the eye it serves", "num"),
 ("trundle-beds", "bought to the floor it rolls out over", "num"),
 ("throw-pillows-and-covers", "bought by the insert they wrap", "qual"),
 ("throw-pillows", "bought to the seat behind them", "qual"),
 ("floor-pillows", "bought for the body that will sit on it", "qual"),
 ("artificial-plants-flowers", "chosen by the light where they will sit", "qual"),
 ("artificial-plants-and-trees-greenery", "bought to the corner it fills", "qual"),
 ("pet-friendly-sofas", "chosen for the claws and the accidents", "qual"),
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