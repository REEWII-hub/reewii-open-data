# -*- coding: utf-8 -*-
"""线上核验 batch28 分片: python scripts\verify_b28_slice.py start end"""
import sys, urllib.request

DOI = "10.5281/zenodo.25243603"
HANDLES = [
 ("seat-cushions-and-chair-pads-patio", "cut to the seat", "num"),
 ("desk-shelf-clocks", "fixed 30 in desk height", "num"),
 ("drinkware-glassware", "same reach rule", "num"),
 ("office-storage-tree", "bought by what goes in it", "qual"),
 ("holiday-for-host", "a consumable or a plant", "qual"),
 ("holiday-for-organizers", "storage, not decor", "qual"),
 ("seasonal-and-holiday-d-cor", "stored by season", "qual"),
 ("outdoor-christmas-decor", "chosen by wind", "qual"),
 ("backgrounds", "judged by the lens", "qual"),
 ("holiday-for-her", "what she already reaches for", "qual"),
]
s = int(sys.argv[1]) if len(sys.argv) > 1 else 0
e = int(sys.argv[2]) if len(sys.argv) > 2 else len(HANDLES)
ok = 0
for h, probe, kind in HANDLES[s:e]:
    try:
        req = urllib.request.Request("https://reewii.com/collections/" + h, headers={"User-Agent": "Mozilla/5.0"})
        html = urllib.request.urlopen(req, timeout=45).read().decode("utf-8", "ignore")
        a = probe in html
        b = (("v2.4.0" in html) and (DOI in html)) if kind == "num" else ("no dataset row" in html)
        ok += 1 if (a and b) else 0
        print("%-36s %5dKB probe=%s note=%s" % (h[:36], len(html) // 1024, a, b))
    except Exception as ex:
        print("%-36s ERROR %s" % (h[:36], ex))
    sys.stdout.flush()
print("PASS %d/%d (slice %d-%d)" % (ok, e - s, s, e))
