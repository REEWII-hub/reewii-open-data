# -*- coding: utf-8 -*-
"""定位线上页面里仍残留的旧计数/旧 DOI 的上下文。"""
import re
import urllib.request

clean = urllib.request.build_opener(urllib.request.ProxyHandler({}))
prox = urllib.request.build_opener(urllib.request.ProxyHandler(
    {"http": "http://127.0.0.1:7890", "https": "http://127.0.0.1:7890"}))
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64) Chrome/131.0 Safari/537.36", "Cache-Control": "no-cache"}

TARGETS = [
    ("ghpages", "https://reewii-hub.github.io/reewii-open-data/?cb=9911", clean,
     r"24 tables|275 rows|25290889|25 tables|287 rows|25448057"),
    ("hf-space", "https://huggingface.co/spaces/reewii/reewii-open-data-explorer/raw/main/index.html?cb=9911", prox,
     r"25290889|25448057"),
    ("rtd", "https://reewii-data-reference.readthedocs.io/en/latest/?cb=9911", clean,
     r"275 rows|422 columns|25290889"),
]

for name, url, o, pat in TARGETS:
    try:
        b = o.open(urllib.request.Request(url, headers=UA), timeout=45).read().decode("utf-8", "replace")
    except Exception as e:
        print(name, "FAIL", str(e)[:70])
        continue
    print("\n#### " + name)
    for m in re.finditer(pat, b):
        s = max(0, m.start() - 110)
        frag = re.sub(r"\s+", " ", b[s:m.end() + 70])
        print("  [%s] ...%s..." % (m.group(0), frag))
