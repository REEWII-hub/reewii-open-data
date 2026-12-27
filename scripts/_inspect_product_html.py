# -*- coding: utf-8 -*-
"""抓商品页 HTML，定位「COMPLETE 9-PIECE」所在区块的 markup 与图片 URL。"""
import io
import os
import re
import urllib.request

HANDLE = "s-9-piece-bakeware-set-nonstick-baking-pans-set-for-oven-muffin-pan-ca-b-0h69ln4y9"
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                   "theme_snapshot", "prod_page.html")

opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
req = urllib.request.Request("https://reewii.com/products/%s" % HANDLE, headers={
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                  "(KHTML, like Gecko) Chrome/131.0 Safari/537.36"})
html = opener.open(req, timeout=90).read().decode("utf-8", "replace")
with io.open(OUT, "w", encoding="utf-8") as f:
    f.write(html)
print("html len:", len(html), "->", OUT)

idx = html.find("COMPLETE 9-PIECE")
print("\nfirst COMPLETE 9-PIECE at", idx)
print(html[max(0, idx - 3000):idx + 400])
