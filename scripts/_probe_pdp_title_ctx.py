# -*- utf-8 -*-
"""看 PDP 标题在渲染 HTML 里的真实位置。"""
import gzip, re, urllib.request
UA = {"User-Agent": "Mozilla/5.0 Chrome/120", "Accept-Encoding": "gzip"}
o = urllib.request.build_opener(urllib.request.ProxyHandler({}))
u = "https://reewii.com/products/pack-of-12-replacement-charcoal-water-filters-for-keurig-brewers-coffe-b-01dnyokhs?cb=102"
r = o.open(urllib.request.Request(u, headers=UA), timeout=180)
b = r.read()
if r.headers.get("Content-Encoding") == "gzip":
    b = gzip.decompress(b)
h = b.decode("utf-8", "replace")
print("len", len(h))
for kw in ["product-title", "product_title", "ProductTitle", "h1", "shopify-product"]:
    print(kw, h.count(kw))
i = h.find("product-title")
print("\n--- product-title 上下文 ---")
print(re.sub(r"\s+", " ", h[max(0, i - 300):i + 300]))
j = h.find("product-title", i + 1)
print("\n--- 第二处 ---")
print(re.sub(r"\s+", " ", h[max(0, j - 300):j + 300]))

