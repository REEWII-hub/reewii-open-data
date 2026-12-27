# -*- utf-8 -*-
"""全量审计集合页（/collections/*）结构化数据：CollectionPage / ItemList / BreadcrumbList / FAQPage。"""
import io, json, re, sys, urllib.request
from concurrent.futures import ThreadPoolExecutor

sys.path.insert(0, r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data\scripts")
from _shop_api import gql  # noqa

OUT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data\dist\collections_handles.json"
AUD = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data\dist\collections_schema_audit.json"

Q = """query($after:String){
  collections(first:100, after:$after){ pageInfo{hasNextPage endCursor}
    nodes{ handle title productsCount{ count } }
  }
}"""
nodes, after = [], None
while True:
    d = gql(Q, {"after": after})["collections"]
    nodes += d["nodes"]
    if not d["pageInfo"]["hasNextPage"]:
        break
    after = d["pageInfo"]["endCursor"]
print("collections:", len(nodes))
json.dump(nodes, io.open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

OP = urllib.request.build_opener(urllib.request.ProxyHandler({}))
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120 Safari/537.36", "Cache-Control": "no-cache"}


def one(c):
    h = c["handle"]
    try:
        html = OP.open(urllib.request.Request("https://reewii.com/collections/%s?cb=aud" % h, headers=UA),
                       timeout=120).read().decode("utf-8", "ignore")
    except Exception as e:
        return {"handle": h, "error": str(e)[:50]}
    types = set()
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
                stack += [v for v in x.values() if isinstance(v, (dict, list))]
            elif isinstance(x, list):
                stack += x
    vis = len(re.findall(r'class="rw-faq__q">', html))
    return {"handle": h, "products": (c.get("productsCount") or {}).get("count"), "types": sorted(types),
            "collectionpage": "CollectionPage" in types, "itemlist": "ItemList" in types,
            "breadcrumb": "BreadcrumbList" in types, "faq": "FAQPage" in types, "vis_faq": vis,
            "bytes": len(html)}


with ThreadPoolExecutor(max_workers=10) as ex:
    res = list(ex.map(one, nodes))
json.dump(res, io.open(AUD, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
errs = [r for r in res if "error" in r]
ok = [r for r in res if "error" not in r]
print("ok:", len(ok), "err:", len(errs))
for k in ("collectionpage", "itemlist", "breadcrumb", "faq"):
    miss = [r for r in ok if not r[k]]
    print("%-14s 有 %d / 缺 %d" % (k, len(ok) - len(miss), len(miss)))
    for r in miss[:12]:
        print("   miss %-40s products=%s" % (r["handle"], r["products"]))
zero = [r for r in ok if r["products"] == 0]
print("空集合(0 商品):", len(zero), [r["handle"] for r in zero][:12])
low = [r for r in ok if r["faq"] and r["vis_faq"] < 5]
print("FAQPage 在但可见问答 <5 条:", len(low), [(r["handle"], r["vis_faq"]) for r in low][:12])
print("done ->", AUD)

