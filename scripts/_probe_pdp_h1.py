# -*- utf-8 -*-
"""看商品页标题的实际标签与模板设置。"""
import gzip, json, re, urllib.request
UA = {"User-Agent": "Mozilla/5.0 Chrome/120", "Accept-Encoding": "gzip"}
o = urllib.request.build_opener(urllib.request.ProxyHandler({}))
u = "https://reewii.com/products/pack-of-12-replacement-charcoal-water-filters-for-keurig-brewers-coffe-b-01dnyokhs?cb=101"
r = o.open(urllib.request.Request(u, headers=UA), timeout=180)
b = r.read()
if r.headers.get("Content-Encoding") == "gzip":
    b = gzip.decompress(b)
h = b.decode("utf-8", "replace")
print("h1/h2 计数:", len(re.findall(r"<h1[ >]", h)), len(re.findall(r"<h2[ >]", h)))
for m in re.finditer(r"<(h[1-6])[^>]*>([^<]{5,90})</\1>", h):
    print("  <%s> %s" % (m.group(1), re.sub(r"\s+", " ", m.group(2)).strip()[:80]))
print("\n含 drawer 的标题片段:")
for m in re.finditer(r'.{0,80}(Dresser|dresser).{0,80}', h):
    s = m.group(0).replace("\n", " ")
    if "<" in s and "class" in s:
        print("   ", s[:160])
