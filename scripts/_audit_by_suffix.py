# -*- coding: utf-8 -*-
"""One collection per template suffix, check H1 count (spaced requests, direct storefront).

Usage: python scripts/_audit_by_suffix.py [max_suffixes]
"""
import io, json, os, re, sys, time, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import gql

UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120 Safari/537.36"}
OPENER = urllib.request.build_opener(urllib.request.ProxyHandler({}))

CQ = """
query($after: String) { collections(first: 250, after: $after) { nodes { handle templateSuffix } pageInfo { hasNextPage endCursor } } }
"""
rows, cur = [], None
while True:
    d = gql(CQ, {"after": cur})["collections"]
    rows += [(n["handle"], n["templateSuffix"] or "(default)") for n in d["nodes"]]
    if not d["pageInfo"]["hasNextPage"]:
        break
    cur = d["pageInfo"]["endCursor"]

by_suffix = {}
for h, s in rows:
    by_suffix.setdefault(s, []).append(h)

limit = int(sys.argv[1]) if len(sys.argv) > 1 else 99
report = []
for s in sorted(by_suffix):
    if len(report) >= limit:
        break
    h = by_suffix[s][0]
    url = "https://reewii.com/collections/%s?cb=%d" % (h, int(time.time()))
    html, status = "", None
    for attempt in range(3):
        try:
            html = OPENER.open(urllib.request.Request(url, headers=UA), timeout=45).read().decode("utf-8", "replace")
            status = 200
            break
        except Exception as e:
            status = str(e)
            time.sleep(8)
    if status != 200:
        report.append({"suffix": s, "handle": h, "status": status})
        print("%-24s %-22s ERR %s" % (s, h, str(status)[:60]))
        continue
    h1 = len(re.findall(r"<h1[\s>]", html))
    ch1 = "rw-ch1__t" in html
    chero = "rw-chero__title" in html
    report.append({"suffix": s, "handle": h, "h1": h1, "ch1": ch1, "chero": chero, "count": len(by_suffix[s])})
    print("%-24s %-22s h1=%d ch1=%-5s chero=%-5s used=%d" % (s, h, h1, ch1, chero, len(by_suffix[s])))
    time.sleep(4)

io.open(r"dist\collections_h1_by_suffix.json", "w", encoding="utf-8").write(
    json.dumps(report, ensure_ascii=False, indent=1))
print("bad:", [(r["suffix"], r.get("h1"), r.get("status")) for r in report if r.get("h1") != 1 or r.get("status")])
