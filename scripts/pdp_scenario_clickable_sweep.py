# -*- coding: utf-8 -*-
"""场景卡片可点性全站抽样：有场景区的商品页里，卡片是否都是链接、网格是否撑满。"""
import json
import os
import re
import sys
import urllib.request
from collections import Counter
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)", "Cache-Control": "no-cache"}
OP = urllib.request.build_opener(urllib.request.ProxyHandler({}))
N = int(sys.argv[1]) if len(sys.argv) > 1 else 120


def get(u, t=60):
    return OP.open(urllib.request.Request(u, headers=UA), timeout=t).read().decode("utf-8", "ignore")


sm = get("https://reewii.com/sitemap_products_1.xml?from=1&to=999999999999", 180)
allh = list(dict.fromkeys(re.findall(r"https://reewii\.com/products/([a-z0-9\-]+)", sm)))
step = max(1, len(allh) // N)
sample = allh[::step][:N]
print("sitemap:", len(allh), "| sampling:", len(sample))


def check(h):
    try:
        html = get("https://reewii.com/products/%s?cc=1" % h)
    except Exception as e:
        return {"handle": h, "status": "FETCH_FAIL", "links": 0, "articles": 0, "detail": str(e)[:50]}
    links = re.findall(r'<a class="pdp-scn__card" href="([^"]+)"', html)
    arts = len(re.findall(r'<article class="pdp-scn__card"', html))
    capped = "minmax(230px, 262px)" in html
    snaps = "scroll-snap-type: x mandatory" in html
    if not links and not arts:
        return {"handle": h, "status": "NO_SECTION", "links": 0, "articles": 0, "detail": ""}
    bad = []
    if arts:
        bad.append("%d non-clickable article cards" % arts)
    for u in links:
        if not u.startswith("/collections/"):
            bad.append("link not a collection: " + u)
    if capped:
        bad.append("grid still capped 262px")
    if not snaps:
        bad.append("mobile swipe strip missing")
    return {"handle": h, "status": "PASS" if not bad else "FAIL", "links": len(links),
            "articles": arts, "detail": "; ".join(bad)}


with ThreadPoolExecutor(max_workers=10) as ex:
    rows = list(ex.map(check, sample))

c = Counter(r["status"] for r in rows)
print("\nsummary:", dict(c))
for r in rows:
    if r["status"] in ("FAIL", "FETCH_FAIL"):
        print("  ", r["status"], r["handle"][:52], "|", r["detail"])

p = os.path.join(ROOT, "dist", "pdp_scenario_clickable_sweep.json")
json.dump({"sampled": len(rows), "summary": dict(c), "rows": rows},
          open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("report ->", p)
