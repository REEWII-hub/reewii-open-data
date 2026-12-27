# -*- utf-8 -*-
"""Dump one product's JSON-LD blocks to inspect offers."""
import json, re, sys, time, urllib.request

op = urllib.request.build_opener(urllib.request.ProxyHandler({}))
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 Chrome/121.0 Safari/537.36"
h = sys.argv[1]
html = op.open(urllib.request.Request("https://reewii.com/products/%s?cb=%d" % (h, int(time.time())), headers={"User-Agent": UA}), timeout=90).read().decode("utf-8", "replace")
blocks = re.findall(r'<script type="application/ld\+json">(.*?)</script>', html, re.S)
print("blocks:", len(blocks))
for b in blocks:
    if '"Product"' in b:
        try:
            d = json.loads(b)
        except Exception:
            print(b[:1500]); continue
        print("keys:", list(d.keys()))
        print(json.dumps({k: d[k] for k in d if k in ("@type", "name", "sku", "image", "offers", "aggregateRating", "brand", "description")}, ensure_ascii=False)[:1200])
