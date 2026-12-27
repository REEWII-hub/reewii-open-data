# -*- coding: utf-8 -*-
"""线上核验 batch21 分片: python scripts\\verify_b21_slice.py start end"""
import sys, urllib.request

HANDLES = [
 ("bathroom", "72 in to turn"),
 ("boho-bathroom-furniture", "44 in in front"),
 ("rustic-bathroom-furniture", "27 in of clear floor"),
 ("storage-cabinets-and-lockers-bathroom", "34 in in front"),
 ("japandi-bathroom-furniture", "96 in turning circle"),
 ("slipcovers", "100 in wall"),
 ("leather-sofas", "108 in wall"),
 ("office-lighting", "12 to 18 in out"),
 ("dining-tables-extendable", "132 by 108 in"),
 ("wine-racks-and-cabinets", "92 in of wall run"),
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
