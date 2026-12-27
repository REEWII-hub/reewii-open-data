# -*- coding: utf-8 -*-
"""Sample 3 replacement handles + overlap checks for suspected duplicate pairs."""
import io, json, urllib.request, urllib.parse

BASE = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data"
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


Q = """query($h:String!,$n:Int!){ collectionByHandle(handle:$h){ title handle
 products(first:$n){ edges{ node{ id title productType priceRangeV2{minVariantPrice{amount}} } } } } }"""

print("### samples")
for h in ["other-everything-else", "string-and-led-strip-lights-solar", "pillow-inserts"]:
    c = gql(Q, {"h": h, "n": 14})["data"]["collectionByHandle"]
    prices = [float(e["node"]["priceRangeV2"]["minVariantPrice"]["amount"]) for e in c["products"]["edges"]]
    types = {}
    for e in c["products"]["edges"]:
        types[e["node"]["productType"]] = types.get(e["node"]["productType"], 0) + 1
    print("\n== %-42s $%d-%d  %s" % (h, min(prices), max(prices),
                                     ", ".join("%s x%d" % (k or '-', v) for k, v in types.items())))
    for e in c["products"]["edges"]:
        print("     -", e["node"]["title"][:85])

print("\n### overlap")
PAIRS = [("bathroom-storage", "bath-and-laundry-bathroom-storage"),
         ("lighting-bulbs-and-accessories", "bath-accessories-cat2"),
         ("office-storage-light", "lighting-bulbs-and-accessories")]
for a, b in PAIRS:
    ia = {e["node"]["id"] for e in gql(Q, {"h": a, "n": 250})["data"]["collectionByHandle"]["products"]["edges"]}
    ib = {e["node"]["id"] for e in gql(Q, {"h": b, "n": 250})["data"]["collectionByHandle"]["products"]["edges"]}
    print("%-40s(%d) vs %-40s(%d) overlap %d" % (a, len(ia), b, len(ib), len(ia & ib)))
