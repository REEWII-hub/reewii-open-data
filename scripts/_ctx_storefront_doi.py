# -*- coding: utf-8 -*-
"""打印 cite / changelog 页里 10.7910 的上下文，判断是引用还是撤回说明。"""
import os
import re
import urllib.request

for k in ("HTTPS_PROXY", "HTTP_PROXY", "https_proxy", "http_proxy"):
    os.environ.pop(k, None)
UA = {"User-Agent": "Mozilla/5.0", "Cache-Control": "no-cache"}

for h in ("cite-reewii-open-data", "open-data-changelog"):
    html = urllib.request.urlopen(urllib.request.Request(
        "https://reewii.com/pages/%s?ctx=1" % h, headers=UA), timeout=90).read().decode("utf-8", "ignore")
    text = re.sub(r"(?is)<(script|style).*?</\1>", " ", html)
    text = re.sub(r"<[^>]+>", " ", text)
    text = re.sub(r"\s+", " ", text)
    for m in re.finditer(r"10\.7910", text):
        print("== %s ==" % h)
        print("   ...", text[max(0, m.start() - 220):m.start() + 200], "...")
