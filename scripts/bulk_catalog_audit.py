#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Pull the whole reewii.com catalog with a GraphQL bulk operation and grade it.

Output: dist/product-bulk.jsonl (raw) + dist/catalog-report.json (stats)
Nothing is modified in Shopify.
"""
import json
import os
import re
import ssl
import time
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

GQL = "https://%s/admin/api/%s/graphql.json" % (shop, ver)


def gql(query, variables=None):
    payload = json.dumps({"query": query, "variables": variables or {}}).encode()
    r = urllib.request.Request(GQL, data=payload, headers={
        "X-Shopify-Access-Token": TOK, "Content-Type": "application/json"})
    with OP.open(r, timeout=120) as resp:
        return json.loads(resp.read().decode())


INNER_QUERY = '''
{
  products(query: "status:active") {
    edges {
      node {
        id
        handle
        title
        productType
        vendor
        createdAt
        descriptionHtml
      }
    }
  }
}
'''


def build_start():
    escaped = INNER_QUERY.replace("\\", "\\\\").replace('"', '\\"').replace("\n", " ")
    return (
        "mutation { bulkOperationRunQuery(query: \"%s\") "
        "{ bulkOperation { id status } userErrors { field message } } }" % escaped
    )

POLL = """
query {
  currentBulkOperation {
    id status errorCode objectCount fileSize url
  }
}
"""


def main():
    os.makedirs(DIST, exist_ok=True)
    res = gql(build_start())
    print("start:", json.dumps(res.get("data", {}).get("bulkOperationRunQuery", res), ensure_ascii=False)[:300])
    url = None
    for i in range(60):
        time.sleep(5)
        st = gql(POLL)["data"]["currentBulkOperation"]
        print("  %-12s objects=%s size=%s" % (st["status"], st["objectCount"], st["fileSize"]))
        if st["status"] in ("COMPLETED", "FAILED", "CANCELED"):
            url = st.get("url")
            if st["status"] != "COMPLETED":
                print("bulk failed:", st.get("errorCode"))
                return
            break
    if not url:
        print("no url")
        return

    raw_path = os.path.join(DIST, "product-bulk.jsonl")
    with OP.open(urllib.request.Request(url), timeout=300) as r, open(raw_path, "wb") as fh:
        fh.write(r.read())
    print("downloaded", os.path.getsize(raw_path), "bytes ->", raw_path)

    rows = []
    with open(raw_path, encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    print("products:", len(rows))

    def words(h):
        return len(re.findall(r"[A-Za-z0-9']+", re.sub(r"<[^>]+>", " ", h or "")))

    for p in rows:
        p["words"] = words(p.get("descriptionHtml"))
        t = (p.get("title") or "").strip()
        p["title"] = t
        p["non_ascii"] = bool(re.search(r"[^\x00-\x7f]", t))
        p["stray_quote"] = bool(re.match(r'^["\']', t))
        p["non_ascii_type"] = bool(re.search(r"[^\x00-\x7f]", p.get("productType") or ""))

    titles = Counter(p["title"].lower() for p in rows)
    dup_titles = {t for t, c in titles.items() if c > 1}
    for p in rows:
        p["dup_title"] = p["title"].lower() in dup_titles

    n = len(rows)
    w = sorted(p["words"] for p in rows)
    stats = {
        "products": n,
        "words_median": w[n // 2] if n else 0,
        "words_p25": w[n // 4] if n else 0,
        "words_p75": w[3 * n // 4] if n else 0,
        "words_lt60": sum(1 for x in w if x < 60),
        "words_ge150": sum(1 for x in w if x >= 150),
        "dup_titles": len(dup_titles),
        "products_with_dup_title": sum(1 for p in rows if p["dup_title"]),
        "non_ascii_title": sum(1 for p in rows if p["non_ascii"]),
        "stray_quote_title": sum(1 for p in rows if p["stray_quote"]),
        "non_ascii_type": sum(1 for p in rows if p["non_ascii_type"]),
        "distinct_types": len({p.get("productType") or "" for p in rows}),
        "distinct_vendors": len({p.get("vendor") or "" for p in rows}),
        "created_by_year": dict(sorted(Counter((p.get("createdAt") or "")[:4] for p in rows).items())),
    }
    print(json.dumps(stats, ensure_ascii=False, indent=1))

    types = Counter((p.get("productType") or "(blank)") for p in rows)
    top_types = types.most_common(15)
    print("\ntop product types:")
    for t, c in top_types:
        print("  %-42s %d" % (t[:42], c))

    with open(os.path.join(DIST, "catalog-report.json"), "w", encoding="utf-8") as fh:
        json.dump({"stats": stats, "top_types": top_types}, fh, ensure_ascii=False, indent=1)
    print("\nsaved", os.path.join(DIST, "catalog-report.json"))


if __name__ == "__main__":
    main()
