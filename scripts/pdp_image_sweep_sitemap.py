# -*- coding: utf-8 -*-
"""大样本全站核对：从 sitemap 均匀抽样商品页，判定描述区图片是否走 contain（不裁切）。

输出 dist/pdp_image_full_sweep2.json
"""
import json
import os
import re
import sys
import urllib.request
from collections import Counter
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)", "Cache-Control": "no-cache"}
OP = urllib.request.build_opener(urllib.request.ProxyHandler({}))
N = int(sys.argv[1]) if len(sys.argv) > 1 else 300


def get(url, timeout=60):
    return OP.open(urllib.request.Request(url, headers=UA), timeout=timeout).read().decode("utf-8", "ignore")


sm = get("https://reewii.com/sitemap_products_1.xml?from=1&to=999999999999", timeout=180)
allh = list(dict.fromkeys(re.findall(r"https://reewii\.com/products/([a-z0-9\-]+)", sm)))
print("sitemap products:", len(allh))
step = max(1, len(allh) // N)
sample = allh[::step][:N]
print("sampling:", len(sample), "step", step)

PDP_BLOCK = re.compile(r"\.pdpd-media\s*\{([^}]*)\}", re.S)
IMG_CONT = re.compile(r"\.pdpd-media\s+img\s*\{[^}]*(?:object-fit:\s*contain[^}]*height:\s*auto|height:\s*auto[^}]*object-fit:\s*contain)", re.S)


def check(h):
    try:
        html = get("https://reewii.com/products/%s?vc=1" % h)
    except Exception as e:
        return {"handle": h, "status": "FETCH_FAIL", "detail": str(e)[:60]}
    blk = PDP_BLOCK.search(html)
    if not blk:
        return {"handle": h, "status": "NO_PDPD", "detail": "no pdpd-media css (other template?)"}
    if re.search(r"aspect-ratio", blk.group(1)):
        return {"handle": h, "status": "BAD", "detail": "pdpd-media has aspect-ratio"}
    if not IMG_CONT.search(html):
        return {"handle": h, "status": "BAD", "detail": "img css not contain+auto"}
    return {"handle": h, "status": "OK", "detail": ""}


with ThreadPoolExecutor(max_workers=10) as ex:
    rows = list(ex.map(check, sample))

c = Counter(r["status"] for r in rows)
print("\nsummary:", dict(c))
for st in ("BAD", "NO_PDPD", "FETCH_FAIL"):
    bad = [r for r in rows if r["status"] == st]
    if bad:
        print("\n--", st, len(bad))
        for r in bad[:30]:
            print("   ", r["handle"][:64], "|", r["detail"])

p = os.path.join(ROOT, "dist", "pdp_image_full_sweep2.json")
json.dump({"sampled": len(rows), "total_products_in_sitemap": len(allh),
           "summary": dict(c), "rows": rows},
          open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("\nreport ->", p)
