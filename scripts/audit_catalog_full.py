#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Pull the full reewii.com catalog via REST cursor pagination and grade it (read-only)."""
import json
import os
import re
import ssl
import urllib.parse
import urllib.request
from collections import Counter

ENV = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-seo\.env"
PROXY = "http://127.0.0.1:7890"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIST = os.path.join(ROOT, "dist")


def load_env(path):
    d = {}
    with open(path, encoding="utf-8-sig") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, v = line.split("=", 1)
            d[k.strip()] = v.strip()
    return d


env = load_env(ENV)
shop, ver = env["SHOPIFY_SHOP"], env["SHOPIFY_API_VERSION"]
ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE
OP = urllib.request.build_opener(
    urllib.request.ProxyHandler({"http": PROXY, "https": PROXY}),
    urllib.request.HTTPSHandler(context=ctx),
)
body = urllib.parse.urlencode({
    "grant_type": "client_credentials",
    "client_id": env["SHOPIFY_CLIENT_ID"],
    "client_secret": env["SHOPIFY_CLIENT_SECRET"],
}).encode()
TOK = json.loads(OP.open(urllib.request.Request(
    "https://%s/admin/oauth/access_token" % shop, data=body,
    headers={"Content-Type": "application/x-www-form-urlencoded"}), timeout=60).read())["access_token"]

FIELDS = "id,handle,title,product_type,vendor,created_at"


def fetch(path):
    url = "https://%s/admin/api/%s/%s" % (shop, ver, path)
    r = urllib.request.Request(url, headers={"X-Shopify-Access-Token": TOK})
    resp = OP.open(r, timeout=180)
    return json.loads(resp.read().decode())["products"], resp.headers.get("Link", "")


def main():
    rows, page, pages = [], "", 0
    while True:
        path = "products.json?limit=250&fields=" + FIELDS
        if page:
            path += "&page_info=" + page
        batch, link = fetch(path)
        rows.extend(batch)
        pages += 1
        if pages % 20 == 0:
            print("  fetched", len(rows), flush=True)
        m = re.search(r'page_info=([^>&]+)', link)
        if not m:
            break
        page = m.group(1)
    print("total products:", len(rows))

    titles = Counter((p.get("title") or "").strip().lower() for p in rows)
    dup = {t for t, c in titles.items() if c > 1}
    types = Counter((p.get("product_type") or "") for p in rows)
    non_ascii_t = sum(1 for p in rows if re.search(r"[^\x00-\x7f]", p.get("title") or ""))
    non_ascii_ty = sum(1 for p in rows if re.search(r"[^\x00-\x7f]", p.get("product_type") or ""))
    stray = sum(1 for p in rows if re.match(r'^["\']', (p.get("title") or "").strip()))
    years = Counter((p.get("created_at") or "")[:4] for p in rows)

    stats = {
        "products": len(rows),
        "dup_title_groups": len(dup),
        "products_in_dup_groups": sum(1 for p in rows if (p.get("title") or "").strip().lower() in dup),
        "non_ascii_title": non_ascii_t,
        "stray_quote_title": stray,
        "non_ascii_product_type": non_ascii_ty,
        "distinct_product_types": len(types),
        "distinct_vendors": len({p.get("vendor") or "" for p in rows}),
        "created_by_year": dict(sorted(years.items())),
        "top_types": types.most_common(20),
    }
    print(json.dumps(stats, ensure_ascii=False, indent=1))

    os.makedirs(DIST, exist_ok=True)
    with open(os.path.join(DIST, "catalog-report.json"), "w", encoding="utf-8") as fh:
        json.dump(stats, fh, ensure_ascii=False, indent=1)
    with open(os.path.join(DIST, "catalog-products.json"), "w", encoding="utf-8") as fh:
        json.dump(rows, fh, ensure_ascii=False)
    print("saved dist/catalog-report.json + catalog-products.json")


if __name__ == "__main__":
    main()
