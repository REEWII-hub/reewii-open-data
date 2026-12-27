# -*- coding: utf-8 -*-
"""Overlap for blankets-and-throws-electric vs bedding-and-textiles, plus last two samples."""
import io, json, collections
import rwsock

BASE = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data"
env = dict(l.strip().split("=", 1) for l in
           io.open(BASE + r"\..\reewii-seo\.env", encoding="utf-8-sig").read().splitlines()
           if "=" in l and not l.strip().startswith("#"))
SHOP = env["SHOPIFY_SHOP"].replace(".myshopify.com", "") + ".myshopify.com"
VER = env["SHOPIFY_API_VERSION"]

import urllib.request, urllib.parse
body = urllib.parse.urlencode({"grant_type": "client_credentials",
                               "client_id": env["SHOPIFY_CLIENT_ID"],
                               "client_secret": env["SHOPIFY_CLIENT_SECRET"]}).encode()
req = urllib.request.Request("https://%s/admin/oauth/access_token" % SHOP, data=body)
TOK = json.loads(urllib.request.urlopen(req, timeout=30).read())["access_token"]


def gql(q, v=None):
    payload = json.dumps({"query": q, "variables": v or {}}).encode()
    req = urllib.request.Request("https://%s/admin/api/%s/graphql.json" % (SHOP, VER), data=payload,
                                 headers={"X-Shopify-Access-Token": TOK,
                                          "Content-Type": "application/json"})
    return json.loads(urllib.request.urlopen(req, timeout=60).read())


Q = """query($h:String!){ collectionByHandle(handle:$h){ productsCount{count}
  products(first:250){ nodes{ id } } } }"""
a, b = "blankets-and-throws-electric", "bedding-and-textiles"
ca = gql(Q, {"h": a})["data"]["collectionByHandle"]
cb = gql(Q, {"h": b})["data"]["collectionByHandle"]
sa = {n["id"] for n in ca["products"]["nodes"]}
sb = {n["id"] for n in cb["products"]["nodes"]}
print("%s %d vs %s %d overlap %d" % (a, ca["productsCount"]["count"], b, cb["productsCount"]["count"], len(sa & sb)))

Q2 = """query($h:String!){ collectionByHandle(handle:$h){ title
  products(first:18){ nodes{ title productType priceRangeV2{minVariantPrice{amount}} } } } }"""
for h in ["bedroom-mattresses-and-bases", "balloons-letter"]:
    c = gql(Q2, {"h": h})["data"]["collectionByHandle"]
    nodes = c["products"]["nodes"]
    types = collections.Counter((n["productType"] or "(none)").strip() for n in nodes)
    prices = [float(n["priceRangeV2"]["minVariantPrice"]["amount"]) for n in nodes]
    print("\n== %-36s $%.0f-%.0f" % (h, min(prices), max(prices)))
    print("   " + ", ".join("%s x%d" % (t, n) for t, n in types.most_common(5)))
    for t in [n["title"] for n in nodes[:5]]:
        print("     -", t[:76])
