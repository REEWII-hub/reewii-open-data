# -*- coding: utf-8 -*-
"""PDP 体检 v2：从真实 sitemap 抽样 PDP，看正文词数 / 结构化数据 / 描述重复度。"""
import os, re, urllib.request

for k in ("HTTPS_PROXY", "HTTP_PROXY", "https_proxy", "http_proxy"):
    os.environ.pop(k, None)
UA = {"User-Agent": "Mozilla/5.0"}


def get(u):
    return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=120).read().decode("utf-8", "ignore")


idx = get("https://reewii.com/sitemap.xml")
locs = re.findall(r"<loc>([^<]+)</loc>", idx)
cols = [u.replace("&amp;", "&") for u in locs if "sitemap_collections" in u]
prods = [u.replace("&amp;", "&") for u in locs if "sitemap_products" in u]
n_col = sum(get(u).count("<loc>") for u in cols)
print("collection sitemaps:", len(cols), "collection urls:", n_col, "| product sitemaps:", len(prods))

sample = []
for u in prods[:2]:
    sample += re.findall(r"<loc>([^<]+)</loc>", get(u))[:3]
print("sampling", len(sample), "PDPs")
for u in sample:
    h = get(u)
    t = re.sub(r"<script.*?</script>|<style.*?</style>", " ", h, flags=re.S)
    t = re.sub(r"<[^>]+>", " ", t)
    words = len(re.split(r"\s+", t.strip()))
    body = re.search(r'"description"\s*:\s*"(.*?)"', h)
    print("%-44s %5dKB words~%-6d Product=%s Offer=%s Rating=%s FAQ=%s"
          % (u.split("/products/")[-1].split("?")[0][:42], len(h) // 1024, words,
             '"Product"' in h, '"Offer"' in h, "AggregateRating" in h, "FAQPage" in h))
