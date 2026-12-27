# -*- utf-8 -*-
"""抽 12 个商品页体检：Product/Offer/AggregateOffer/FAQPage/BreadcrumbList/Review + H1/JSON 解析。"""
import gzip, json, random, re, urllib.request

UA = {"User-Agent": "Mozilla/5.0 Chrome/120", "Accept-Encoding": "gzip"}
o = urllib.request.build_opener(urllib.request.ProxyHandler({}))


def get(u):
    r = o.open(urllib.request.Request(u, headers=UA), timeout=180)
    b = r.read()
    if r.headers.get("Content-Encoding") == "gzip":
        b = gzip.decompress(b)
    return b.decode("utf-8", "replace")


idx = get("https://reewii.com/sitemap.xml")
subs = [x.replace("&amp;", "&") for x in re.findall(r"<loc>(.*?)</loc>", idx) if "sitemap_products_" in x]
allp = []
for s in subs[:3]:
    allp += re.findall(r"<loc>(.*?)</loc>", get(s))
random.seed(7)
sample = random.sample(allp, 12)

rows = []
for u in sample:
    h = get(u + "?cb=91")
    types, bad = set(), 0
    for m in re.finditer(r'<script[^>]+application/ld\+json[^>]*>([\s\S]*?)</script>', h):
        try:
            d = json.loads(m.group(1).strip())
        except Exception:
            bad += 1
            continue
        stack = d if isinstance(d, list) else [d]
        while stack:
            x = stack.pop()
            if isinstance(x, dict):
                t = x.get("@type")
                if isinstance(t, list):
                    types.update(t)
                elif t:
                    types.add(t)
                stack.extend([v for v in x.values() if isinstance(v, (dict, list))])
            elif isinstance(x, list):
                stack.extend(x)
    h1 = len(re.findall(r"<h1[\s>]", h))
    row = {"url": u.replace("https://reewii.com", ""),
           "Product": "Product" in types, "Offer": ("Offer" in types or "AggregateOffer" in types),
           "FAQPage": "FAQPage" in types, "Breadcrumb": "BreadcrumbList" in types,
           "Review": ("Review" in types or "AggregateRating" in types),
           "h1": h1, "bad": bad}
    rows.append(row)
    print("%-50s %s" % (row["url"][:50], {k: row[k] for k in ("Product", "Offer", "FAQPage", "Breadcrumb", "Review", "h1", "bad")}))

print("\n缺 Product:", sum(1 for r in rows if not r["Product"]),
      "| 缺 Offer:", sum(1 for r in rows if not r["Offer"]),
      "| 缺 FAQPage:", sum(1 for r in rows if not r["FAQPage"]),
      "| 缺 Breadcrumb:", sum(1 for r in rows if not r["Breadcrumb"]),
      "| 缺 Review:", sum(1 for r in rows if not r["Review"]),
      "| JSON坏:", sum(1 for r in rows if r["bad"]),
      "| H1!=1:", sum(1 for r in rows if r["h1"] != 1))

