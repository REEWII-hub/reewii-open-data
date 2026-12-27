# -*- coding: utf-8 -*-
"""只数分片里的 URL 数量，不抓页面。"""
import re
import sys
import urllib.request

OP = urllib.request.build_opener(urllib.request.ProxyHandler({}))
UA = {"User-Agent": "Mozilla/5.0", "Cache-Control": "no-cache"}
SH = [
    "https://reewii.com/sitemap_collections_1.xml?from=677395923238&to=687017558310",
    "https://reewii.com/sitemap_collections_2.xml?from=687017591078&to=687272591654",
    "https://reewii.com/sitemap_articles_1.xml",
    "https://reewii.com/sitemap_pages_1.xml?from=167158907174&to=173705429286",
]
for s in SH:
    try:
        b = OP.open(urllib.request.Request(s, headers=UA), timeout=90).read().decode("utf-8", "ignore")
        n = len(re.findall(r"<loc>", b))
        print("%-58s %5d urls  %d bytes" % (s.split("/")[-1][:56], n, len(b)))
    except Exception as e:
        print(s, "ERR", str(e)[:70])
