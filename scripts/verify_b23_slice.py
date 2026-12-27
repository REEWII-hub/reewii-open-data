# -*- coding: utf-8 -*-
"""线上核验 batch23（定性块）分片: python scripts\\verify_b23_slice.py start end"""
import sys, urllib.request

HANDLES = [
 ("christmas-decor", "layering problem"),
 ("gifts-shop", "category does the choosing"),
 ("party-supplies", "bought as a set"),
 ("party-and-celebration", "reads as a theme"),
 ("household-supplies-decor", "survives daily use"),
 ("christmas", "decided by the tree and the lights"),
 ("seasonal-and-holiday", "without re-furnishing"),
 ("holiday", "room's existing palette"),
 ("string-lights", "follow one line"),
 ("novelty-lighting", "a single accent"),
]
s = int(sys.argv[1]) if len(sys.argv) > 1 else 0
e = int(sys.argv[2]) if len(sys.argv) > 2 else len(HANDLES)
ok = 0
for h, probe in HANDLES[s:e]:
    try:
        req = urllib.request.Request("https://reewii.com/collections/" + h, headers={"User-Agent": "Mozilla/5.0"})
        html = urllib.request.urlopen(req, timeout=45).read().decode("utf-8", "ignore")
        a = probe in html
        b = "no dataset row" in html
        ok += 1 if (a and b) else 0
        print("%-34s %5dKB probe=%s note=%s" % (h[:34], len(html) // 1024, a, b))
    except Exception as ex:
        print("%-34s ERROR %s" % (h[:34], ex))
    sys.stdout.flush()
print("PASS %d/%d (slice %d-%d)" % (ok, e - s, s, e))
