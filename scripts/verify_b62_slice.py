# -*- coding: utf-8 -*-
"""线上核验 batch62 分片: python scripts\verify_b62_slice.py start end"""
import sys, urllib.request

DOI = "10.5281/zenodo.25243603"
HANDLES = [
 ("mid-century-modern-home-furniture", "judged by proportion rather than size", "qual"),
 ("mid-century-modern-dining-room-furniture", "picked at the table edge", "qual"),
 ("japandi-bedroom-furniture", "bought in fewer pieces", "qual"),
 ("farmhouse-home-furniture", "bought for the wear they will take", "qual"),
 ("contemporary-home-furniture", "bought as a system", "qual"),
 ("contemporary-kitchen-furniture", "bought around the working triangle", "qual"),
 ("contemporary-dining-room-furniture", "bought by the sightline", "qual"),
 ("rocking-chairs", "bought by the swing it needs", "qual"),
 ("wreath-hangers", "bought by the door it hangs on", "qual"),
 ("umbrellas-and-bases", "bought by the wind they meet", "qual"),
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