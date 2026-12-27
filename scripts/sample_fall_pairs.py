# -*- coding: utf-8 -*-
"""Sample the two fall pairs to decide which side is the better canonical."""
import io, json, urllib.request, urllib.parse

env = dict(l.strip().split("=", 1) for l in
           io.open(r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-seo\.env",
                   encoding="utf-8-sig").read().splitlines()
           if "=" in l and not l.strip().startswith("#"))
SHOP = env["SHOPIFY_SHOP"].replace(".myshopify.com", "") + ".myshopify.com"
VER = env["SHOPIFY_API_VERSION"]
body = urllib.parse.urlencode({"grant_type": "client_credentials",
                               "client_id": env["SHOPIFY_CLIENT_ID"],
                               "client_secret": env["SHOPIFY_CLIENT_SECRET"]}).encode()
TOK = json.loads(urllib.request.urlopen(
    urllib.request.Request("https://%s/admin/oauth/access_token" % SHOP, data=body), timeout=30).read())["access_token"]


def gql(q, v=None):
    payload = json.dumps({"query": q, "variables": v or {}}).encode()
    req = urllib.request.Request("https://%s/admin/api/%s/graphql.json" % (SHOP, VER), data=payload,
                                 headers={"X-Shopify-Access-Token": TOK, "Content-Type": "application/json"})
    r = json.loads(urllib.request.urlopen(req, timeout=60).read())
    if "errors" in r:
        raise RuntimeError(json.dumps(r["errors"])[:300])
    return r


Q = """query($h:String!){ collectionByHandle(handle:$h){ handle title
 metafield(namespace:"global", key:"title_tag"){ value }
 products(first:20){nodes{title productType}} } }"""
for h in ["fall-gifts", "fall-gift-basket", "fall-kitchen-textiles", "fall-dish-cloths-dish-towels"]:
    c = gql(Q, {"h": h})["data"]["collectionByHandle"]
    if not c:
        print("MISSING", h); continue
    print("== %-30s %s  [seo: %s]" % (c["handle"], c["title"],
                                      (c["metafield"] or {}).get("value")))
    for p in c["products"]["nodes"]:
        print("     -", (p["productType"] or "?")[:38], "|", p["title"][:78])
