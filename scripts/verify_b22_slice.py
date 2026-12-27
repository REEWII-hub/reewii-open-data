# -*- coding: utf-8 -*-
"""线上核验 batch22 分片: python scripts\\verify_b22_slice.py start end"""
import sys, urllib.request

HANDLES = [
 ("picture-frames", "centre at 55 in"),
 ("home-d-cor-frames-and-albums", "two rows of three"),
 ("home-wall-decor", "centres at 71 in"),
 ("living-room-cozy", "50 to 67 in long"),
 ("standard-bed-frames-platform", "64 by 83 in"),
 ("modern-office-chair", "102 in"),
 ("modern-home-office-furniture", "138 in room depth"),
 ("wall-mounted-mirrors", "centres at 52 in"),
 ("massage-sofas", "4 in behind its back"),
 ("boho-living-room-furniture", "126 in of room"),
]
s = int(sys.argv[1]) if len(sys.argv) > 1 else 0
e = int(sys.argv[2]) if len(sys.argv) > 2 else len(HANDLES)
ok = 0
for h, probe in HANDLES[s:e]:
    try:
        req = urllib.request.Request("https://reewii.com/collections/" + h, headers={"User-Agent": "Mozilla/5.0"})
        html = urllib.request.urlopen(req, timeout=45).read().decode("utf-8", "ignore")
        a = probe in html
        b = "v2.4.0" in html
        c = "10.5281/zenodo.25243603" in html
        ok += 1 if (a and b and c) else 0
        print("%-38s %5dKB probe=%s v240=%s doi=%s" % (h[:38], len(html) // 1024, a, b, c))
    except Exception as ex:
        print("%-38s ERROR %s" % (h[:38], ex))
    sys.stdout.flush()
print("PASS %d/%d (slice %d-%d)" % (ok, e - s, s, e))
