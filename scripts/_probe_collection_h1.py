# -*- utf-8 -*-
"""看集合页两个 H1 的真实文本与所在区块。"""
import gzip, re, urllib.request
UA = {"User-Agent": "Mozilla/5.0 Chrome/120", "Accept-Encoding": "gzip"}
o = urllib.request.build_opener(urllib.request.ProxyHandler({}))
u = "https://reewii.com/collections/shop-bedroom?cb=112"
r = o.open(urllib.request.Request(u, headers=UA), timeout=180)
b = r.read()
if r.headers.get("Content-Encoding") == "gzip":
    b = gzip.decompress(b)
h = b.decode("utf-8", "replace")
for m in re.finditer(r"<h1([^>]*)>([\s\S]{0,160}?)</h1>", h):
    print("H1 attrs:", re.sub(r"\s+", " ", m.group(1))[:200])
    print("   text:", re.sub(r"<[^>]+>|\s+", " ", m.group(2)).strip()[:120])
    s = max(0, m.start() - 220)
    print("   before:", re.sub(r"\s+", " ", h[s:m.start()])[-160:])
    print()
