# -*- coding: utf-8 -*-
"""线上核验 batch57 分片: python scripts\verify_b57_slice.py start end"""
import sys, urllib.request

DOI = "10.5281/zenodo.25243603"
HANDLES = [
 ("bathroom-lighting", "set by the mirror", "num"),
 ("appliance-mixers-grinders", "wants a 36 in appliance zone", "num"),
 ("bells-sleigh-bells", "bought by the door they hang on", "qual"),
 ("seasonal-tinsel", "bought by the tree it dresses", "qual"),
 ("holiday-ornament-storage", "bought by the collection in January", "qual"),
 ("holiday-occ-thanksgiving", "bought by the table they sit on", "qual"),
 ("lighting-bulbs-and-accessories", "bought by the fitting and the room", "qual"),
 ("figurine-ornaments", "bought by the branch it hangs from", "qual"),
 ("pillow-protectors", "bought by the pillow inside it", "qual"),
 ("file-cabinets-storage-cabinets", "bought by what goes in it", "qual"),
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