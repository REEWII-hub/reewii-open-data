# -*- coding: utf-8 -*-
"""Peek at the head of two data page bodies (pages query, no pageByHandle in 2026-10)."""
import io, json, urllib.request, urllib.parse

BASE = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data"
env = dict(l.strip().split("=", 1) for l in
           io.open(r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-seo\.env",
                   encoding="utf-8-sig").read().splitlines()
           if "=" in l and not l.strip().startswith("#"))
SHOP = env["SHOPIFY_SHOP"].replace(".myshopify.com", "") + ".myshopify.com"
VER = env["SHOPIFY_API_VERSION"]
b = urllib.parse.urlencode({"grant_type": "client_credentials",
                            "client_id": env["SHOPIFY_CLIENT_ID"],
                            "client_secret": env["SHOPIFY_CLIENT_SECRET"]}).encode()
TOK = json.loads(urllib.request.urlopen(
    urllib.request.Request("https://%s/admin/oauth/access_token" % SHOP, data=b), timeout=30).read())["access_token"]


def gql(q, v=None):
    payload = json.dumps({"query": q, "variables": v or {}}).encode()
    req = urllib.request.Request("https://%s/admin/api/%s/graphql.json" % (SHOP, VER), data=payload,
                                 headers={"X-Shopify-Access-Token": TOK, "Content-Type": "application/json"})
    r = json.loads(urllib.request.urlopen(req, timeout=90).read())
    if "errors" in r:
        raise RuntimeError(json.dumps(r["errors"])[:300])
    return r


Q = """query($q:String!){ pages(first:5, query:$q){ nodes{ id handle title body
 metafield(namespace:"custom", key:"answer_block"){ value } } } }"""
for h in ["closet-depth-sizes", "open-data"]:
    nodes = gql(Q, {"q": "handle:" + h})["data"]["pages"]["nodes"]
    p = next((n for n in nodes if n["handle"] == h), None)
    if not p:
        print("MISSING", h); continue
    body = p["body"]
    print("== %s  body=%d chars  h1=%d h2=%d  answer_block=%s"
          % (h, len(body), body.count("<h1"), body.count("<h2"), bool(p["metafield"])))
    print(body[:900].replace("\n", " "))
    print()
