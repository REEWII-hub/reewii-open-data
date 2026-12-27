# -*- coding: utf-8 -*-
"""打印旧口径出现的上下文。"""
import os
import re
import urllib.request

for k in ("HTTPS_PROXY", "HTTP_PROXY", "https_proxy", "http_proxy"):
    os.environ.pop(k, None)
UA = {"User-Agent": "Mozilla/5.0", "Cache-Control": "no-cache"}
JOBS = [
    ("cite-reewii-open-data", [r"24 furniture dimension", r"v2\.3\.0"]),
    ("open-data-changelog", [r"24 tables", r"275 rows", r"24 datasets", r"24-table"]),
    ("mattress-sizes", [r"v2\.3\.0"]),
]
for h, pats in JOBS:
    html = urllib.request.urlopen(urllib.request.Request(
        "https://reewii.com/pages/%s?ctx=2" % h, headers=UA), timeout=90).read().decode("utf-8", "ignore")
    t = re.sub(r"(?is)<(script|style).*?</\1>", " ", html)
    t = re.sub(r"<[^>]+>", " ", t)
    t = re.sub(r"\s+", " ", t)
    print("==========", h)
    for p in pats:
        for m in list(re.finditer(p, t, re.I))[:3]:
            print("  [%s] ... %s ..." % (p, t[max(0, m.start() - 130):m.start() + 130]))
