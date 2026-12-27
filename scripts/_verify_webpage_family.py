# -*- utf-8 -*-
"""按 WebPage 族（WebPage/ContactPage/AboutPage/TechArticle）复核覆盖率，并重试超时页。"""
import io, json, re, urllib.request, gzip

rows = json.load(io.open("dist/pages_schema_matrix.json", encoding="utf-8"))
FAM = ("WebPage", "ContactPage", "AboutPage", "TechArticle", "Article")
ok = [r for r in rows if r.get("status") == 200]
miss = [r["url"].replace("https://reewii.com", "") for r in ok if not any(r.get(t) for t in FAM)]
print("WebPage 族覆盖 %d/%d | 仍缺: %s" % (len(ok) - len(miss), len(ok), miss or "-"))
from collections import Counter
c = Counter()
for r in ok:
    for t in FAM:
        if r.get(t):
            c[t] += 1
print("  类型:", dict(c))

# 重试超时页
UA = {"User-Agent": "Mozilla/5.0 Chrome/120", "Accept-Encoding": "gzip"}
o = urllib.request.build_opener(urllib.request.ProxyHandler({}))
u = "https://reewii.com/pages/bedroom-circulation?cb=71"
r = o.open(urllib.request.Request(u, headers=UA), timeout=180)
b = r.read()
if r.headers.get("Content-Encoding") == "gzip":
    b = gzip.decompress(b)
h = b.decode("utf-8", "replace")
print("\nbedroom-circulation:", r.status, "| FAQPage", '"FAQPage"' in h,
      "| WebPage", any('"%s"' % t in h for t in FAM), "| h1", len(re.findall(r"<h1[ >]", h)))
