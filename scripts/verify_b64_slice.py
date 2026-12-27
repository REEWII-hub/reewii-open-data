# -*- coding: utf-8 -*-
"""线上核验 batch64 分片: python scripts\verify_b64_slice.py start end"""
import sys, urllib.request

DOI = "10.5281/zenodo.25243603"
HANDLES = [
 ("glam-chair", "bought by the corner it fills", "qual"),
 ("fall-front-door", "dressed by the weather it faces", "qual"),
 ("storage-garage-and-utility", "bought by the ceiling it works under", "qual"),
 ("novelty-lamps-booklight", "bought by the page it lights", "qual"),
 ("mixers", "bought by the bowl it has to fill", "qual"),
 ("living-clocks", "bought by the wall it hangs on", "qual"),
 ("fondue", "bought by the table it sits on", "qual"),
 ("cookie-presses", "bought by the dough you make", "qual"),
 ("waste", "bought by the room it hides in", "qual"),
 ("accent-chairs-wood", "bought by the floor under it", "qual"),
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