#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Pull the full reewii.com catalog with since_id pagination (deterministic, no looping)
and classify duplicate-title copies. Read-only.
"""
import json
import os
import re
import ssl
import time
import urllib.parse
import urllib.request
from collections import Counter, defaultdict

ENV = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-seo\.env"
PROXY = "http://127.0.0.1:7890"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIST = os.path.join(ROOT, "dist")

FIELDS = "id,handle,title,product_type,vendor,created_at,published_at"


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


def fetch(since_id):
    path = "products.json?limit=250&fields=" + FIELDS
    if since_id:
        path += "&since_id=%s" % since_id
    url = "https://%s/admin/api/%s/%s" % (shop, ver, path)
    for attempt in range(4):
        try:
            r = urllib.request.Request(url, headers={"X-Shopify-Access-Token": TOK})
            with OP.open(r, timeout=120) as resp:
                return json.loads(resp.read().decode())["products"]
        except Exception as exc:  # noqa: BLE001
            if attempt == 3:
                raise
            print("   retry", attempt + 1, type(exc).__name__, flush=True)
            time.sleep(3)


def norm(title):
    t = (title or "").strip()
    t = t.strip("\"'` \u3000")
    t = re.sub(r"\s+", " ", t).lower()
    return t


def main():
    rows, since, pages = [], 0, 0
    while True:
        batch = fetch(since)
        if not batch:
            break
        rows.extend(batch)
        pages += 1
        since = max(p["id"] for p in batch)
        if pages % 20 == 0:
            print("  fetched", len(rows), flush=True)
        if len(batch) < 250:
            break
    print("total products:", len(rows))

    groups = defaultdict(list)
    for p in rows:
        groups[norm(p["title"])].append(p)

    dup_groups = {k: v for k, v in groups.items() if len(v) > 1}
    extras = []
    for k, v in dup_groups.items():
        v = sorted(v, key=lambda p: p["id"])
        extras.extend(v[1:])  # keep the oldest, unpublish the rest

    by_year = Counter((p.get("created_at") or "")[:4] for p in rows)
    stats = {
        "products": len(rows),
        "distinct_normalized_titles": len(groups),
        "dup_groups": len(dup_groups),
        "dup_extra_copies": len(extras),
        "pct_dup_copies": round(100.0 * len(extras) / max(1, len(rows)), 2),
        "created_by_year": dict(sorted(by_year.items())),
        "distinct_types": len({p.get("product_type") or "" for p in rows}),
    }
    print(json.dumps(stats, ensure_ascii=False, indent=1))

    biggest = sorted(dup_groups.items(), key=lambda kv: -len(kv[1]))[:10]
    print("\nlargest duplicate groups:")
    for k, v in biggest:
        print("  x%-4d %s" % (len(v), k[:76]))

    os.makedirs(DIST, exist_ok=True)
    with open(os.path.join(DIST, "catalog-report.json"), "w", encoding="utf-8") as fh:
        json.dump(stats, fh, ensure_ascii=False, indent=1)
    with open(os.path.join(DIST, "dup-extra-ids.json"), "w", encoding="utf-8") as fh:
        json.dump([{"id": p["id"], "handle": p["handle"], "title": p["title"]} for p in extras],
                  fh, ensure_ascii=False)
    with open(os.path.join(DIST, "catalog-all.json"), "w", encoding="utf-8") as fh:
        json.dump(rows, fh, ensure_ascii=False)
    print("\nsaved dist/catalog-report.json, dup-extra-ids.json, catalog-all.json")


if __name__ == "__main__":
    main()
