# -*- coding: utf-8 -*-
"""Type/title profile for the 17 style x room collections, to write copy that matches reality."""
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


thin = json.loads(io.open(BASE + r"\dist\collections_still_thin.json", encoding="utf-8").read())
handles = [t["handle"] for t in thin if t["products"] in (48, 66)]

Q = """query($h:String!){ collectionByHandle(handle:$h){ id title
  products(first:48){ nodes{ title productType priceRangeV2{minVariantPrice{amount}} } } } }"""
out = {}
for h in handles:
    c = gql(Q, {"h": h})["data"]["collectionByHandle"]
    nodes = c["products"]["nodes"]
    types = collections.Counter((n["productType"] or "(none)").strip() for n in nodes)
    prices = [float(n["priceRangeV2"]["minVariantPrice"]["amount"]) for n in nodes]
    out[h] = {"id": c["id"], "title": c["title"], "types": types.most_common(),
              "min": min(prices), "max": max(prices),
              "sample": [n["title"] for n in nodes[:8]]}
    print("\n== %s (%s) $%.0f-%.0f" % (h, c["title"], out[h]["min"], out[h]["max"]))
    print("   " + ", ".join("%s x%d" % (t, n) for t, n in types.most_common(7)))
    for t in out[h]["sample"][:5]:
        print("     -", t[:80])
io.open(BASE + r"\dist\style_room_profile.json", "w", encoding="utf-8").write(
    json.dumps(out, ensure_ascii=False, indent=1))
