#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Shorten the SEO titles of the 8 reewii.com data pages that run past 60 chars.

Dry run by default; pass --apply to write through the Admin GraphQL API.
"""
import json
import os
import ssl
import sys
import urllib.parse
import urllib.request

ENV = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-seo\.env"
PROXY = "http://127.0.0.1:7890"

NEW = {
    "coffee-table-sizes": "Coffee Table Size: 42-56 in by Sofa, 24 in Deep",
    "kitchen-island-aisle-width": "Kitchen Island Aisle: 108 in Solo, 138 in Seated",
    "desk-chair-clearance": "Desk Clearance: 102 in of Floor for a 48 in Desk",
    "curtain-rod-length": "Curtain Rod Length: 72 in Rod, 144 in Fabric",
    "wall-art-hanging-height": "Wall Art Height: 55 in Over a Sofa, 57 in Bare",
    "bathroom-vanity-clearance": "Vanity Clearance: 30 x 48 in Floor, 60 in Circle",
    "dining-chair-pullout": "Dining Chair Pull-Out: 30 in to Sit, 66 in for ADA",
    "laundry-clearance": "Washer Dryer Clearance: 58 x 72 in Side-by-Side",
}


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


def opener():
    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE
    h = urllib.request.ProxyHandler({"http": PROXY, "https": PROXY})
    return urllib.request.build_opener(h, urllib.request.HTTPSHandler(context=ctx))


env = load_env(ENV)
shop, ver = env["SHOPIFY_SHOP"], env["SHOPIFY_API_VERSION"]
op = opener()

body = urllib.parse.urlencode({
    "grant_type": "client_credentials",
    "client_id": env["SHOPIFY_CLIENT_ID"],
    "client_secret": env["SHOPIFY_CLIENT_SECRET"],
}).encode()
req = urllib.request.Request("https://%s/admin/oauth/access_token" % shop, data=body,
                             headers={"Content-Type": "application/x-www-form-urlencoded"})
tok = json.loads(op.open(req, timeout=60).read())["access_token"]
print("token ok", tok[:8] + "...")


def gql(query, variables=None):
    url = "https://%s/admin/api/%s/graphql.json" % (shop, ver)
    payload = json.dumps({"query": query, "variables": variables or {}}).encode()
    r = urllib.request.Request(url, data=payload, headers={
        "X-Shopify-Access-Token": tok, "Content-Type": "application/json"})
    out = json.loads(op.open(r, timeout=90).read())
    if "errors" in out:
        raise SystemExit("graphql error: %s" % json.dumps(out["errors"])[:500])
    return out["data"]


Q = """
query {
  pages(first: 100) {
    nodes { id handle title seo { title description } }
  }
}
"""

data = gql(Q)
by_handle = {n["handle"]: n for n in data["pages"]["nodes"]}
print("pages fetched:", len(by_handle))

M = """
mutation pageUpdate($id: ID!, $page: PageUpdateInput!) {
  pageUpdate(id: $id, page: $page) {
    page { id handle title seo { title } }
    userErrors { field message }
  }
}
"""

apply = "--apply" in sys.argv
for handle, newtitle in NEW.items():
    node = by_handle.get(handle)
    if not node:
        print("!! missing page:", handle)
        continue
    cur = (node.get("seo") or {}).get("title") or ""
    flag = "OK" if len(newtitle) <= 60 else "TOO LONG"
    print("\n%-30s %s len=%d %s" % (handle, flag, len(newtitle), newtitle))
    print("   current seo.title:", repr(cur) if cur else "(empty, template-derived)")
    if not apply:
        continue
    res = gql(M, {"id": node["id"], "page": {"seo": {"title": newtitle}}})
    errs = res["pageUpdate"]["userErrors"]
    if errs:
        print("   FAILED:", errs)
    else:
        print("   updated ->", res["pageUpdate"]["page"]["seo"]["title"])

if not apply:
    print("\n(dry run; add --apply to write)")
