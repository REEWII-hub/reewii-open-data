# -*- coding: utf-8 -*-
"""扫主站关键页面的旧口径残留：24 tables / 275 rows / 24 datasets / v2.3.0 引用。"""
import os
import re
import urllib.request

for k in ("HTTPS_PROXY", "HTTP_PROXY", "https_proxy", "http_proxy"):
    os.environ.pop(k, None)
UA = {"User-Agent": "Mozilla/5.0", "Cache-Control": "no-cache"}

PAGES = ["open-data", "cite-reewii-open-data", "open-data-changelog",
         "furniture-clearance-dimensions", "lighting-placement", "mattress-sizes",
         "about", "open-data-api"]
PATS = [r"24 tables", r"275 rows", r"24 datasets", r"24 furniture dimension",
        r"v2\.3\.0", r"24-table"]
for h in PAGES:
    try:
        html = urllib.request.urlopen(urllib.request.Request(
            "https://reewii.com/pages/%s?num=1" % h, headers=UA), timeout=90).read().decode("utf-8", "ignore")
    except Exception as e:
        print("%-30s ERR %s" % (h, str(e)[:40]))
        continue
    t = re.sub(r"(?is)<(script|style).*?</\1>", " ", html)
    t = re.sub(r"<[^>]+>", " ", t)
    t = re.sub(r"\s+", " ", t)
    hits = {}
    for p in PATS:
        n = len(re.findall(p, t, re.I))
        if n:
            hits[p] = n
    print("%-30s %6dKB  %s" % (h, len(html) // 1024, hits if hits else "clean"))
