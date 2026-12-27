# -*- coding: utf-8 -*-
"""复核 gh-pages / readthedocs 是否已按新口径重建（带 cache-bust 参数）。"""
import json
import re
import urllib.request
import time

clean = urllib.request.build_opener(urllib.request.ProxyHandler({}))
prox = urllib.request.build_opener(urllib.request.ProxyHandler(
    {"http": "http://127.0.0.1:7890", "https": "http://127.0.0.1:7890"}))
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/131.0 Safari/537.36",
      "Cache-Control": "no-cache"}
ts = str(int(time.time()))

def probe(name, url, opener):
    try:
        b = opener.open(urllib.request.Request(url, headers=UA), timeout=45).read().decode("utf-8", "replace")
    except Exception as e:
        print("%-12s FAIL %s" % (name, str(e)[:70]))
        return
    f = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", b))
    old = {k: len(re.findall(p, f)) for k, p in
           [("24t", r"24 tables"), ("275r", r"275 rows"), ("422c", r"422 columns"),
            ("v2.2.0", r"v2\.2\.0"), ("d89", "25290889")]}
    new = {k: len(re.findall(p, f)) for k, p in
           [("25t", r"25 tables"), ("287r", r"287 rows"), ("438c", r"438 columns"),
            ("v2.4.0", r"v2\.4\.0"), ("d57", "25448057")]}
    print("%-12s old=%s | new=%s | bytes=%d" % (name, old, new, len(b)))

probe("ghpages", "https://reewii-hub.github.io/reewii-open-data/?cb=" + ts, clean)
probe("gh-idx", "https://reewii-hub.github.io/reewii-open-data/index.html?cb=" + ts, clean)
probe("rtd-home", "https://reewii-data-reference.readthedocs.io/en/latest/?cb=" + ts, clean)
probe("rtd-index", "https://reewii-data-reference.readthedocs.io/en/latest/index.html?cb=" + ts, clean)
probe("hf-space", "https://huggingface.co/spaces/reewii/reewii-open-data-explorer/raw/main/index.html?cb=" + ts, prox)

# RTD 构建状态
try:
    r = urllib.request.Request("https://readthedocs.org/api/v3/projects/reewii-data-reference/builds/?limit=3",
                               headers=UA)
    j = json.loads(clean.open(r, timeout=45).read().decode())
    for b in j.get("results", [])[:3]:
        print("RTD build:", b.get("version"), b.get("state"), b.get("finished"), b.get("created"))
except Exception as e:
    print("RTD api fail:", str(e)[:90])
