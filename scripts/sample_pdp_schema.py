# -*- utf-8 -*-
"""Sample PDP structured data: Product / Offer / Breadcrumb / FAQPage / H1 / price."""

import json, random, re, sys, time, urllib.request
sys.path.insert(0, "scripts")
from _shop_api import gql

op = urllib.request.build_opener(urllib.request.ProxyHandler({}))
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0 Safari/537.36"

Q = """query($after: String) { products(first: 60, after: $after) { pageInfo { hasNextPage endCursor } nodes { handle } } }"""
rows, after, has = [], None, True
while has and len(rows) < 600:
    d = gql(Q, {"after": after})["products"]
    rows += d["nodes"]; has = d["pageInfo"]["hasNextPage"]; after = d["pageInfo"]["endCursor"]

random.seed(11)
handles = [p["handle"] for p in random.sample(rows, 10)]
for h in handles:
    ok = False
    for attempt in range(3):
        try:
            req = urllib.request.Request("https://reewii.com/products/%s?cb=%d" % (h, int(time.time())), headers={"User-Agent": UA})
            html = op.open(req, timeout=90).read().decode("utf-8", "replace")
            ok = True
            break
        except Exception as e:
            print("   retry:", str(e)[:40]); time.sleep(20)
    if not ok:
        print("%-46s FETCH FAIL" % h[:46]); continue
    res = {t: len(re.findall(r'"@type"\s*:\s*"%s"' % t, html)) for t in
           ["Product", "Offer", "AggregateRating", "BreadcrumbList", "FAQPage", "WebPage", "Organization"]}
    h1 = len(re.findall(r"<h1", html))
    price = re.search(r'"price"\s*:\s*"([^"]+)"', html)
    print("%-46s h1 %d | %s | price %s" % (h[:46], h1, res, price.group(1) if price else None))
    time.sleep(18)
