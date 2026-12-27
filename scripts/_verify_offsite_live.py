# -*- coding: utf-8 -*-
"""核对外站副本线上口径：旧口径（24t/275r/422c/v2.2.0 DOI）与真值（25t/287r/438c/v2.4.0 DOI）计数。"""
import re
import urllib.request

PROXY = "http://127.0.0.1:7890"
op = urllib.request.build_opener(urllib.request.ProxyHandler({"http": PROXY, "https": PROXY}))
clean = urllib.request.build_opener(urllib.request.ProxyHandler({}))
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131.0 Safari/537.36",
      "Cache-Control": "no-cache", "Pragma": "no-cache"}

TARGETS = [
    ("hf-card", "https://huggingface.co/datasets/reewii/reewii-open-data/raw/main/README.md", op),
    ("hf-space", "https://huggingface.co/spaces/reewii/reewii-open-data-explorer/raw/main/index.html", op),
    ("ghpages", "https://reewii-hub.github.io/reewii-open-data/", clean),
    ("gh-llms", "https://reewii-hub.github.io/reewii-open-data/llms.txt", clean),
    ("readthedocs", "https://reewii-data-reference.readthedocs.io/en/latest/", clean),
    ("kaggle", "https://www.kaggle.com/datasets/reewiishop/reewii-open-data", clean),
]

OLD = [("24 tables", r"24 tables"), ("275 rows", r"275 rows"), ("422 columns", r"422 columns"),
       ("v2.2.0", r"v2\.2\.0"), ("doi25290889", "25290889")]
NEW = [("25 tables", r"25 tables"), ("287 rows", r"287 rows"), ("438 columns", r"438 columns"),
       ("v2.4.0", r"v2\.4\.0"), ("doi25448057", "25448057")]

for name, url, o in TARGETS:
    try:
        body = o.open(urllib.request.Request(url, headers=UA), timeout=45).read().decode("utf-8", "replace")
    except Exception as e:
        print("%-12s FETCH-FAIL %s" % (name, str(e)[:80]))
        continue
    flat = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", body))
    olds = sum(len(re.findall(p, flat)) for _, p in OLD)
    news = sum(len(re.findall(p, flat)) for _, p in NEW)
    detail = " ".join("%s=%d" % (k, len(re.findall(p, flat))) for k, p in OLD if re.findall(p, flat))
    print("%-12s old=%d new=%d bytes=%d %s" % (name, olds, news, len(body), detail))
