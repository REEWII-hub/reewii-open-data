# -*- coding: utf-8 -*-
"""打印 changelog / cite 页的 <title>、meta description、H1。"""
import os
import re
import urllib.request

for k in ("HTTPS_PROXY", "HTTP_PROXY", "https_proxy", "http_proxy"):
    os.environ.pop(k, None)
UA = {"User-Agent": "Mozilla/5.0", "Cache-Control": "no-cache"}
for h in ("open-data-changelog", "cite-reewii-open-data", "open-data"):
    html = urllib.request.urlopen(urllib.request.Request(
        "https://reewii.com/pages/%s?head=1" % h, headers=UA), timeout=90).read().decode("utf-8", "ignore")
    head = html[:html.find("</head>")]
    t = re.search(r"(?is)<title>(.*?)</title>", head)
    d = re.search(r'(?is)<meta[^>]+name="description"[^>]+content="([^"]*)"', head)
    h1 = re.search(r"(?is)<h1[^>]*>(.*?)</h1>", html)
    strip = lambda s: re.sub(r"\s+", " ", re.sub("<[^>]+>", "", s or "")).strip()
    print("==", h)
    print("  <title>:", strip(t.group(1)) if t else None)
    print("  desc   :", strip(d.group(1)) if d else None)
    print("  <h1>   :", strip(h1.group(1)) if h1 else None)
