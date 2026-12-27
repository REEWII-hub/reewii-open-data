# -*- coding: utf-8 -*-
"""线上核验 batch60 分片: python scripts\verify_b60_slice.py start end"""
import sys, urllib.request

DOI = "10.5281/zenodo.25243603"
HANDLES = [
 ("standard-bed-frames-daybed", "A daybed takes a twin at 38 by 75 in", "num"),
 ("fall-tablescape-dining", "bought by the table it dresses", "qual"),
 ("novelty-lamps-salt", "bought by the shelf it sits on", "qual"),
 ("lamp-sets", "bought by the room it lights", "qual"),
 ("fall-dried-plants", "bought by the vase you already own", "qual"),
 ("christmas-tree-stands", "bought by the trunk it has to hold", "qual"),
 ("bed-linen", "bought by the mattress depth", "qual"),
 ("rustic-dining-room-furniture", "bought by the floor they sit on", "qual"),
 ("kettles-tea-machines", "bought by the counter it stands on", "qual"),
 ("electric-throws", "bought by the sofa it covers", "qual"),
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