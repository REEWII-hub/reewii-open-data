# -*- utf-8 -*-
"""抽 8 个集合页：CollectionPage/ItemList/BreadcrumbList/FAQPage + H1。"""
import gzip, json, random, re, urllib.request
UA = {"User-Agent": "Mozilla/5.0 Chrome/120", "Accept-Encoding": "gzip"}
o = urllib.request.build_opener(urllib.request.ProxyHandler({}))


def get(u):
    r = o.open(urllib.request.Request(u, headers=UA), timeout=180)
    b = r.read()
    if r.headers.get("Content-Encoding") == "gzip":
        b = gzip.decompress(b)
    return r.status, b.decode("utf-8", "replace")


idx = get("https://reewii.com/sitemap.xml")[1]
subs = [x.replace("&amp;", "&") for x in re.findall(r"<loc>(.*?)</loc>", idx) if "sitemap_collections" in x]
allc = []
for s in subs:
    allc += re.findall(r"<loc>(.*?)</loc>", get(s)[1])
print("集合总数:", len(allc))
random.seed(11)
for u in random.sample(allc, 8):
    st, h = get(u + "?cb=111")
    types = set()
    for m in re.finditer(r'<script[^>]+application/ld\+json[^>]*>([\s\S]*?)</script>', h):
        try:
            d = json.loads(m.group(1).strip())
        except Exception:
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
    print("%-46s %d  CP=%s ItemList=%s BC=%s FAQ=%s h1=%d" % (
        u.replace("https://reewii.com/collections/", "")[:46], st,
        "CollectionPage" in types, "ItemList" in types, "BreadcrumbList" in types,
        "FAQPage" in types, len(re.findall(r"<h1[\s>]", h))))
