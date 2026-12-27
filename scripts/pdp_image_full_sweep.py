# -*- coding: utf-8 -*-
"""全站 PDP 描述区图片是否完整：从集合抓商品，逐个抓页判定。

判定逻辑（直连，清代理）：
- 页内有 `.pdpd-media img {... object-fit: contain ... height: auto}` 且 .pdpd-media 无 aspect-ratio
  → 走的是已修的 product.json 描述区，PASS
- 页内没有 pdpd → 说明用了别的商品模板，记录 handle，并检查其描述区是否还有固定高/cover 裁切
"""
import json
import os
import re
import sys
import urllib.request
from concurrent.futures import ThreadPoolExecutor

HOST = "https://reewii.com"
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)", "Cache-Control": "no-cache"}
OP = urllib.request.build_opener(urllib.request.ProxyHandler({}))
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIMIT = int(sys.argv[1]) if len(sys.argv) > 1 else 240


def get(url, timeout=60):
    return OP.open(urllib.request.Request(url, headers=UA), timeout=timeout).read().decode("utf-8", "ignore")


def collection_products(handle, pages=2):
    hs = []
    for p in range(1, pages + 1):
        try:
            j = json.loads(get("%s/collections/%s/products.json?limit=250&page=%d" % (HOST, handle, p)))
        except Exception:
            return hs
        hs += [x["handle"] for x in j.get("products", [])]
        if len(j.get("products", [])) < 250:
            break
    return hs


COLLS = ["bedding", "sofa", "lighting", "kids", "bedroom-furniture", "clocks",
         "garden-pots", "bakeware", "mattress", "patio-furniture", "office-furniture", "all"]
handles = []
for c in COLLS:
    got = collection_products(c, pages=2)
    print("collection %-18s %4d products" % (c, len(got)))
    for h in got[:max(4, LIMIT // len(COLLS))]:
        if h not in handles:
            handles.append(h)
handles = handles[:LIMIT]
print("sampling:", len(handles))

PDP_IMG_OK = re.compile(r"\.pdpd-media\s+img\s*\{[^}]*object-fit:\s*contain[^}]*height:\s*auto", re.S)
PDP_IMG_OK2 = re.compile(r"\.pdpd-media\s+img\s*\{[^}]*height:\s*auto[^}]*object-fit:\s*contain", re.S)
PDP_BLOCK = re.compile(r"\.pdpd-media\s*\{([^}]*)\}", re.S)
# 别的模板可能用的描述容器裁切写法
BAD_CSS = re.compile(r"(object-fit:\s*cover)", re.I)


def check(h):
    try:
        html = get("%s/products/%s?vc=1" % (HOST, h))
    except Exception as e:
        return {"handle": h, "status": "FETCH_FAIL", "detail": str(e)[:60]}
    blk = PDP_BLOCK.search(html)
    img_ok = bool(PDP_IMG_OK.search(html) or PDP_IMG_OK2.search(html))
    if blk:
        ar = re.search(r"aspect-ratio", blk.group(1))
        if img_ok and not ar:
            return {"handle": h, "status": "OK_PDPD", "detail": ""}
        return {"handle": h, "status": "BAD_PDPD", "detail": "aspect-ratio=%s img_ok=%s" % (bool(ar), img_ok)}
    # 非 pdpd 模板：看描述区附近有没有 cover 裁切
    m = re.search(r"(product__description|rte|product-description)", html, re.I)
    cov = BAD_CSS.search(html)
    return {"handle": h, "status": "OTHER_TPL", "detail": "rte=%s cover_css=%s" % (bool(m), bool(cov))}


with ThreadPoolExecutor(max_workers=12) as ex:
    rows = list(ex.map(check, handles))

from collections import Counter
c = Counter(r["status"] for r in rows)
print("\n", dict(c))
for st in ("BAD_PDPD", "OTHER_TPL", "FETCH_FAIL"):
    bad = [r for r in rows if r["status"] == st]
    if bad:
        print("\n--", st, len(bad))
        for r in bad[:25]:
            print("   ", r["handle"][:60], "|", r["detail"])

out = {"sampled": len(rows), "summary": dict(c), "rows": rows}
p = os.path.join(ROOT, "dist", "pdp_image_full_sweep.json")
json.dump(out, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("\nreport ->", p)
