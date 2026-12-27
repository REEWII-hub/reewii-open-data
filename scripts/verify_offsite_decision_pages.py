# -*- coding: utf-8 -*-
"""核验 GitHub / HF 上的决策页是否已上线"""
import urllib.request, os

os.environ.setdefault("HTTPS_PROXY", "http://127.0.0.1:7890")
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131.0"}

targets = [
    ("https://raw.githubusercontent.com/REEWII-hub/reewii-open-data/main/README.md", False),
    ("https://huggingface.co/datasets/reewii/reewii-open-data/raw/main/README.md", True),
]
for u, via_proxy in targets:
    h = dict(UA)
    req = urllib.request.Request(u, headers=h)
    if via_proxy:
        op = urllib.request.build_opener(urllib.request.ProxyHandler(
            {"http": "http://127.0.0.1:7890", "https": "http://127.0.0.1:7890"}))
        r = op.open(req, timeout=90)
    else:
        r = urllib.request.urlopen(req, timeout=90)
    t = r.read().decode("utf-8", "ignore")
    print(u.split("/")[2], r.status, len(t),
          "| decision heading:", "Decision pages" in t or "decision pages" in t,
          "| apt:", t.count("apartment-furniture-clearance-chart"),
          "| ada:", t.count("ada-vs-design-guideline-clearance"))
