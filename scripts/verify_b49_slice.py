# -*- coding: utf-8 -*-
"""线上核验 batch49 分片: python scripts\verify_b49_slice.py start end"""
import sys, urllib.request

DOI = "10.5281/zenodo.25243603"
HANDLES = [
 ("storage-cabinets-and-lockers-wall", "bought to the aisle in front of them", "num"),
 ("bed-pillows", "bought to the mattress width", "num"),
 ("island-lights", "spaced centre to centre rather than counted", "num"),
 ("figurine-lamps", "set like any bedside light", "num"),
 ("modern-end-table", "placed off the sofa, not against it", "num"),
 ("outdoor-storage", "bought by what the weather does to it", "qual"),
 ("seat-floor-cushions", "bought for the body that uses them", "qual"),
 ("christmas-wreaths", "bought by the door it hangs on", "qual"),
 ("dining-and-kitchen-tabletop-and-kitchenware", "bought by the way the table is set", "qual"),
 ("security-and-flood-lights", "bought for the ground they must cover", "qual"),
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