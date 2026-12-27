#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Add Shopify's native noindex flag (seo.hidden = 1) to utility pages that should
never be indexed. Dry run by default; --apply writes.

Pages targeted:
  log-in-to-view-price : a price-gate utility page, no search value
"""
import json
import os
import ssl
import sys
import urllib.parse
import urllib.request

ENV = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-seo\.env"
PROXY = "http://127.0.0.1:7890"
TARGETS = ["log-in-to-view-price"]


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
op = urllib.request.build_opener(
    urllib.request.ProxyHandler({"http": PROXY, "https": PROXY}),
    urllib.request.HTTPSHandler(context=ctx),
)
body = urllib.parse.urlencode({
    "grant_type": "client_credentials",
    "client_id": env["SHOPIFY_CLIENT_ID"],
    "client_secret": env["SHOPIFY_CLIENT_SECRET"],
}).encode()
tok = json.loads(op.open(urllib.request.Request(
    "https://%s/admin/oauth/access_token" % shop, data=body,
    headers={"Content-Type": "application/x-www-form-urlencoded"}), timeout=60).read())["access_token"]


def call(method, path, payload=None):
    url = "https://%s/admin/api/%s/%s" % (shop, ver, path)
    data = json.dumps(payload).encode() if payload is not None else None
    r = urllib.request.Request(url, data=data, method=method,
                               headers={"X-Shopify-Access-Token": tok,
                                        "Content-Type": "application/json"})
    with op.open(r, timeout=90) as resp:
        return json.loads(resp.read().decode())


apply = "--apply" in sys.argv
pages = call("GET", "pages.json?limit=250&fields=id,handle,title")["pages"]
by_handle = {p["handle"]: p for p in pages}
print("pages:", len(pages))

for handle in TARGETS:
    p = by_handle.get(handle)
    if not p:
        print("!! missing page", handle)
        continue
    print("\n%s  id=%s  title=%s" % (handle, p["id"], p["title"]))
    existing = call("GET", "pages/%s/metafields.json?namespace=seo&key=hidden" % p["id"]).get("metafields", [])
    print("   current seo.hidden:", existing[0]["value"] if existing else "(none)")
    if not apply:
        continue
    payload = {"metafield": {"namespace": "seo", "key": "hidden", "value": "1",
                             "type": "integer"}}
    if existing:
        res = call("PUT", "pages/%s/metafields/%s.json" % (p["id"], existing[0]["id"]), payload)
    else:
        res = call("POST", "pages/%s/metafields.json" % p["id"], payload)
    print("   saved ->", res["metafield"]["namespace"], res["metafield"]["key"], "=", res["metafield"]["value"])

if not apply:
    print("\n(dry run; add --apply to write)")
