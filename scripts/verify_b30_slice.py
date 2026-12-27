# -*- coding: utf-8 -*-
"""线上核验 batch30 分片: python scripts\verify_b30_slice.py start end"""
import sys, urllib.request

DOI = "10.5281/zenodo.25243603"
HANDLES = [
 ("rustic-entryway-furniture", "the shallowest case", "num"),
 ("traditional-entryway-tables", "the tightest traffic", "num"),
 ("traditional-entryway-furniture", "what it takes from the route", "num"),
 ("japandi-coffee-tables", "only works with the gap", "num"),
 ("coffee-tables-mdf", "the finish, not the geometry", "num"),
 ("traditional-entryway-cabinet", "bought by depth class", "num"),
 ("wearable-blankets", "by the person and by the chair", "qual"),
 ("fall-throw-pillow-covers", "a size up from the insert", "qual"),
 ("scandinavian", "a light decision", "qual"),
 ("gift-wrap-supplies", "stored as a kit", "qual"),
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
        print("%-38s %5dKB probe=%s note=%s" % (h[:38], len(html) // 1024, a, b))
    except Exception as ex:
        print("%-38s ERROR %s" % (h[:38], ex))
    sys.stdout.flush()
print("PASS %d/%d (slice %d-%d)" % (ok, e - s, s, e))
