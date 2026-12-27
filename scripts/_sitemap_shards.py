# -*- coding: utf-8 -*-
"""列出 sitemap index 里的所有分片（按类型归类）。"""
import re
import urllib.request
from collections import Counter

OP = urllib.request.build_opener(urllib.request.ProxyHandler({}))
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)", "Cache-Control": "no-cache"}
sm = OP.open(urllib.request.Request("https://reewii.com/sitemap.xml", headers=UA), timeout=90).read().decode("utf-8", "ignore")
locs = [l.replace("&amp;", "&") for l in re.findall(r"<loc>([^<]+)</loc>", sm)]
kinds = Counter(re.sub(r"_\d+\.xml.*$", "", l.split("/")[-1]) for l in locs)
print("分片总数:", len(locs))
for k, v in kinds.items():
    print("  %-34s %d" % (k, v))
print("\n非 product 分片:")
for l in locs:
    if "/products/" not in l:
        print("  ", l)
