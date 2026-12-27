# -*- coding: utf-8 -*-
"""抽 style 页里的集合链接，拿到每种风格真实可用的「by room」地址。"""
import re
import urllib.request

OP = urllib.request.build_opener(urllib.request.ProxyHandler({}))
UA = {"User-Agent": "Mozilla/5.0", "Cache-Control": "no-cache"}
for s in ["boho", "modern", "french-country", "shabby-chic", "japandi"]:
    u = "https://reewii.com/pages/style-%s?cb=2" % s
    try:
        html = OP.open(urllib.request.Request(u, headers=UA), timeout=90).read().decode("utf-8", "ignore")
    except Exception as e:
        print(s, "ERR", str(e)[:50])
        continue
    links = re.findall(r'href="(/collections/[^"?#]+)', html)
    seen = []
    for l in links:
        if l not in seen:
            seen.append(l)
    print("\n== %s: %d 个集合链接" % (s, len(seen)))
    for l in seen[:14]:
        print("   ", l)
