# -*- coding: utf-8 -*-
"""打印外站旧口径的上下文片段，判断是历史语境还是当前口径错误。"""
import re
import urllib.request

CLEAN = urllib.request.build_opener(urllib.request.ProxyHandler({}))
PROX = urllib.request.build_opener(urllib.request.ProxyHandler(
    {"http": "http://127.0.0.1:7890", "https": "http://127.0.0.1:7890"}))
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                    "(KHTML, like Gecko) Chrome/131.0 Safari/537.36"}

TARGETS = [
    ("ghpages", "https://reewii-hub.github.io/reewii-open-data/", CLEAN),
    ("readthedocs", "https://reewii-data-reference.readthedocs.io/", CLEAN),
    ("kaggle", "https://www.kaggle.com/datasets/reewiishop/reewii-open-data", CLEAN),
    ("hf-card", "https://huggingface.co/datasets/reewii/reewii-open-data/raw/main/README.md", PROX),
    ("zenodo", "https://zenodo.org/api/records/25243603", PROX),
]
PATS = [r"24\s+(?:datasets|tables)", r"275\s+rows", r"v2\.2\.0", r"dataverse", r"10\.7910",
        r"25\s+(?:datasets|tables)", r"287\s+rows", r"v2\.4\.0"]

for name, url, op in TARGETS:
    try:
        body = op.open(urllib.request.Request(url, headers=UA), timeout=45).read().decode("utf-8", "replace")
    except Exception as e:
        print("== %s FAIL %s" % (name, str(e)[:70]))
        continue
    flat = re.sub(r"<[^>]+>", " ", body)
    flat = re.sub(r"\s+", " ", flat)
    print("== %s  len=%d" % (name, len(flat)))
    seen = set()
    for p in PATS:
        for m in re.finditer(p, flat, re.I):
            s = max(0, m.start() - 90)
            snip = flat[s:m.end() + 90]
            key = snip[:60]
            if key in seen:
                continue
            seen.add(key)
            print("   [%s] ...%s..." % (p, snip))
    print()
