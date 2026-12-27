# -*- coding: utf-8 -*-
"""批量复核 look / tour 页 FAQ 是否上线（可见条数与 schema 一致）。"""
import json
import re
import urllib.request

OP = urllib.request.build_opener(urllib.request.ProxyHandler({}))
UA = {"User-Agent": "Mozilla/5.0", "Cache-Control": "no-cache"}
data = json.load(open("data/look_tour_faq_5q.json", encoding="utf-8"))
ok, bad = 0, []
for h in data:
    u = "https://reewii.com/pages/%s?cb=q1" % h
    try:
        html = OP.open(urllib.request.Request(u, headers=UA), timeout=100).read().decode("utf-8", "ignore")
    except Exception as e:
        bad.append((h, "ERR " + str(e)[:40]))
        continue
    vis = re.findall(r'class="rw-faq__q">([^<]+)<', html)
    sch = None
    for m in re.finditer(r'<script[^>]*type="application/ld\+json"[^>]*>(.*?)</script>', html, re.S):
        if '"FAQPage"' in m.group(1):
            try:
                sch = json.loads(m.group(1).strip())
            except Exception:
                sch = None
    names = [q["name"] for q in (sch or {}).get("mainEntity", [])]
    want = [x["q"] for x in data[h]["faq"]]
    good = len(vis) == len(want) and names == vis
    ok += 1 if good else 0
    if not good:
        bad.append((h, "可见%d/schema%d" % (len(vis), len(names))))
    print("%-44s %s" % (h, "PASS" if good else "FAIL"))
print("\n%d/%d PASS" % (ok, len(data)))
for b in bad:
    print("  FAIL", b)
