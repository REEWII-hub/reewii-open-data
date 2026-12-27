# -*- utf-8 -*-
"""对上一轮抓取失败的集合页做降并发重试，合并进 dist/collections_schema_audit.json。"""
import io, json, re, urllib.request
from concurrent.futures import ThreadPoolExecutor

AUD = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data\dist\collections_schema_audit.json"
OP = urllib.request.build_opener(urllib.request.ProxyHandler({}))
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120 Safari/537.36", "Cache-Control": "no-cache"}

res = json.load(io.open(AUD, encoding="utf-8"))
bad = [r for r in res if "error" in r]
print("retry targets:", len(bad))


def one(r):
    h = r["handle"]
    for attempt in range(3):
        try:
            html = OP.open(urllib.request.Request("https://reewii.com/collections/%s?cb=rt%d" % (h, attempt),
                                                  headers=UA), timeout=150).read().decode("utf-8", "ignore")
            break
        except Exception as e:
            html = None
            last = str(e)[:50]
    if html is None:
        return {"handle": h, "error": last}
    types = set()
    nfaq = 0
    for m in re.finditer(r'<script[^>]*type="application/ld\+json"[^>]*>(.*?)</script>', html, re.S):
        try:
            stack = [json.loads(m.group(1).strip())]
        except Exception:
            continue
        while stack:
            x = stack.pop()
            if isinstance(x, dict):
                t = x.get("@type")
                if isinstance(t, list):
                    types.update(t)
                elif t:
                    types.add(t)
                if t in ("FAQPage", ["FAQPage"]):
                    nfaq = len(x.get("mainEntity") or [])
                stack += [v for v in x.values() if isinstance(v, (dict, list))]
            elif isinstance(x, list):
                stack += x
    return {"handle": h, "products": r.get("products"), "types": sorted(types),
            "collectionpage": "CollectionPage" in types, "itemlist": "ItemList" in types,
            "breadcrumb": "BreadcrumbList" in types, "faq": "FAQPage" in types,
            "vis_faq": html.count("<details"), "faq_entities": nfaq, "bytes": len(html)}


with ThreadPoolExecutor(max_workers=3) as ex:
    fixed = list(ex.map(one, bad))
idx = {r["handle"]: i for i, r in enumerate(res)}
for f in fixed:
    res[idx[f["handle"]]] = f
json.dump(res, io.open(AUD, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

ok = [r for r in res if "error" not in r]
err = [r for r in res if "error" in r]
print("ok:", len(ok), "err:", len(err))
for k in ("collectionpage", "itemlist", "breadcrumb", "faq"):
    miss = [r["handle"] for r in ok if not r[k]]
    print("%-14s 缺 %d %s" % (k, len(miss), miss[:8]))
small = [(r["handle"], r.get("faq_entities")) for r in ok if r["faq"] and r.get("faq_entities", 0) < 5]
print("FAQ 实体 <5 的:", len(small), small[:10])
