# -*- utf-8 -*-
"""全量集合页体检：1008 个集合，统计 H1 数 / CollectionPage / ItemList / Breadcrumb / FAQPage / 状态码。

并发 10，直连 storefront。结果落 dist/collections_audit.json
"""
import gzip, io, json, os, re, urllib.request
from collections import Counter
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIST = os.path.join(ROOT, "dist")
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0) Chrome/120", "Accept-Encoding": "gzip"}


def get(u, tries=2):
    last = None
    for _ in range(tries):
        try:
            o = urllib.request.build_opener(urllib.request.ProxyHandler({}))
            r = o.open(urllib.request.Request(u, headers=UA), timeout=90)
            b = r.read()
            if r.headers.get("Content-Encoding") == "gzip":
                b = gzip.decompress(b)
            return r.status, b.decode("utf-8", "replace")
        except Exception as e:
            last = e
    raise last


idx = get("https://reewii.com/sitemap.xml")[1]
subs = [x.replace("&amp;", "&") for x in re.findall(r"<loc>(.*?)</loc>", idx) if "sitemap_collections" in x]
urls = []
for s in subs:
    urls += re.findall(r"<loc>(.*?)</loc>", get(s)[1])
print("集合 URL:", len(urls))


def probe(u):
    row = {"url": u.replace("https://reewii.com", "")}
    try:
        st, h = get(u + "?ca=1")
    except Exception as e:
        row["error"] = str(e)[:60]
        return row
    row["status"] = st
    types = set()
    for m in re.finditer(r'<script[^>]+application/ld\+json[^>]*>([\s\S]*?)</script>', h):
        try:
            d = json.loads(m.group(1).strip())
        except Exception:
            row["bad"] = row.get("bad", 0) + 1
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
    row["h1"] = len(re.findall(r"<h1[\s>]", h))
    row["CP"] = "CollectionPage" in types
    row["IL"] = "ItemList" in types
    row["BC"] = "BreadcrumbList" in types
    row["FAQ"] = "FAQPage" in types
    m = re.search(r"<title>(.*?)</title>", h, re.S)
    row["tlen"] = len(re.sub(r"\s+", " ", m.group(1)).strip()) if m else 0
    return row


rows = []
with ThreadPoolExecutor(max_workers=10) as ex:
    for i, r in enumerate(ex.map(probe, urls), 1):
        rows.append(r)
        if i % 200 == 0:
            print("  ...", i)

io.open(os.path.join(DIST, "collections_audit.json"), "w", encoding="utf-8").write(
    json.dumps(rows, ensure_ascii=False))
ok = [r for r in rows if r.get("status") == 200]
print("\n200:", len(ok), "/", len(rows), "| 出错:", len([r for r in rows if r.get("error") or r.get("status") != 200]))
print("H1 分布:", dict(Counter(r.get("h1") for r in ok)))
for k in ("CP", "IL", "BC", "FAQ"):
    print("  %-4s %d/%d" % (k, sum(1 for r in ok if r.get(k)), len(ok)))
print("JSON 解析失败页数:", sum(1 for r in ok if r.get("bad")))
print("title>65:", sum(1 for r in ok if r.get("tlen", 0) > 65))
h1bad = [r["url"] for r in ok if r.get("h1") != 1]
print("H1!=1 示例:", h1bad[:10], "| 共", len(h1bad))
