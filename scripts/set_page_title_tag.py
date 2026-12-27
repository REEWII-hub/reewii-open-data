#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Set the SEO title (metafield global.title_tag) for the 8 over-long data pages.

Why metafield and not page.title: theme.liquid prints {{ page_title }}, and Shopify
automatically substitutes the global.title_tag metafield for it. That overrides the
<title> without touching the on-page H1.

theme.liquid also appends " - ReeWii" only when page_title.size < 49, so every value
below is kept at 49-60 characters: no suffix, no SERP truncation.

Dry run by default; --apply writes.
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
    "coffee-table-sizes": "Coffee Table Size: 42-56 in Wide, 24 in Deep, 104 in",
    "kitchen-island-aisle-width": "Kitchen Island Aisle: 108 in Solo, 138 in with Seats",
    "desk-chair-clearance": "Desk Clearance: 102 in of Floor for a 48 in Desk Top",
    "curtain-rod-length": "Curtain Rod Length: 72 in Rod, 144 in Fabric, 60 in",
    "wall-art-hanging-height": "Wall Art Height: 55 in Over a Sofa, 57 in Bare Wall",
    "bathroom-vanity-clearance": "Vanity Clearance: 30 x 48 in Floor, 60 in Turn Circle",
    "dining-chair-pullout": "Dining Chair Pull-Out: 30 in to Sit, 66 in for ADA",
    "laundry-clearance": "Washer and Dryer Clearance: 58 x 72 in Side-by-Side",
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


def call(method, path, payload=None):
    url = "https://%s/admin/api/%s/%s" % (shop, ver, path)
    data = json.dumps(payload).encode() if payload is not None else None
    r = urllib.request.Request(url, data=data, method=method,
                               headers={"X-Shopify-Access-Token": tok,
                                        "Content-Type": "application/json"})
    with op.open(r, timeout=90) as resp:
        return json.loads(resp.read().decode())


pages = call("GET", "pages.json?limit=250&fields=id,handle,title")["pages"]
by_handle = {p["handle"]: p for p in pages}
print("pages:", len(pages))

apply = "--apply" in sys.argv
for handle, value in NEW.items():
    n = len(value)
    ok = 49 <= n <= 60
    flag = "OK" if ok else "OUT-OF-RANGE"
    print("\n%-30s len=%2d %-13s %s" % (handle, n, flag, value))
    p = by_handle.get(handle)
    if not p:
        print("   !! page missing")
        continue
    existing = call("GET", "pages/%s/metafields.json?namespace=global&key=title_tag" % p["id"]).get("metafields", [])
    cur = existing[0]["value"] if existing else ""
    print("   page.title:", p["title"][:80])
    print("   current global.title_tag:", repr(cur) if cur else "(none)")
    if not apply or not ok:
        continue
    payload = {"metafield": {"namespace": "global", "key": "title_tag",
                             "value": value, "type": "single_line_text_field"}}
    if existing:
        res = call("PUT", "pages/%s/metafields/%s.json" % (p["id"], existing[0]["id"]), payload)
    else:
        res = call("POST", "pages/%s/metafields.json" % p["id"], payload)
    print("   saved ->", res["metafield"]["value"])

if not apply:
    print("\n(dry run; add --apply to write)")
