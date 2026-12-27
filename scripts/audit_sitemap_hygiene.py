# -*- coding: utf-8 -*-
"""sitemap 卫生检查：非 /products/ 的 loc、重复 loc、抽样跟随跳转看落点。"""
import os, re, urllib.request

for k in ("HTTPS_PROXY", "HTTP_PROXY", "https_proxy", "http_proxy"):
    os.environ.pop(k, None)
UA = {"User-Agent": "Mozilla/5.0"}


def fetch(u):
    r = urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=90)
    return r.geturl(), r.status, r.read().decode("utf-8", "ignore")


idx = fetch("https://reewii.com/sitemap.xml")[2]
locs = [u.replace("&amp;", "&") for u in re.findall(r"<loc>([^<]+)</loc>", idx)]
prods = [u for u in locs if "sitemap_products" in u]

all_locs, odd = [], []
for u in prods[:3]:
    x = fetch(u)[2]
    ls = [v.replace("&amp;", "&") for v in re.findall(r"<loc>([^<]+)</loc>", x)]
    all_locs += ls
    odd += [v for v in ls if "/products/" not in v]
print("sampled sitemaps:", 3, "locs:", len(all_locs), "| non-product locs:", len(odd), odd[:3])
print("first 3 product locs:", all_locs[:3])
print("duplicate locs in sample:", len(all_locs) - len(set(all_locs)))

import random
random.seed(7)
sample = random.sample(all_locs, min(40, len(all_locs)))
bad = 0
for u in sample:
    try:
        final, code, _ = fetch(u)
    except Exception as ex:
        print("ERR  %-60s %s" % (u[:58], ex))
        bad += 1
        continue
    if final.rstrip("/") != u.rstrip("/") or code != 200:
        bad += 1
        print("MOVE %-58s -> %s (%s)" % (u[:56], final[:60], code))
print("checked:", len(sample), "moved_or_error:", bad)
