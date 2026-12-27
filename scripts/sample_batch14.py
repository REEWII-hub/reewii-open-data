# -*- coding: utf-8 -*-
"""Sample top products for the next batch, dump to JSON + readable output."""
import io, json, re, urllib.request, urllib.parse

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


Q = """query($h:String!,$n:Int!){ collectionByHandle(handle:$h){ title
 products(first:$n){ edges{ node{ title productType priceRangeV2{minVariantPrice{amount}}
 variants(first:1){edges{node{title}}}} } } } }"""

HANDLES = ["ornaments-ball", "bathroom-storage", "picture-and-display-lights", "wearable-blankets-kids",
           "bath-and-laundry-bathroom-storage", "lighting-bulbs-and-accessories",
           "wreaths-garlands-and-swags-swag", "bath-pillows", "platform-beds-king",
           "office-storage-light", "bath-accessories-cat2", "candleholders-and-lanterns-candlestick"]

out = {}
for h in HANDLES:
    c = gql(Q, {"h": h, "n": 14})["data"]["collectionByHandle"]
    if not c:
        print("MISSING", h); continue
    prices = [float(e["node"]["priceRangeV2"]["minVariantPrice"]["amount"]) for e in c["products"]["edges"]]
    types = {}
    for e in c["products"]["edges"]:
        types[e["node"]["productType"]] = types.get(e["node"]["productType"], 0) + 1
    out[h] = {"title": c["title"], "prices": [min(prices), max(prices)],
              "types": types,
              "items": [e["node"]["title"][:85] for e in c["products"]["edges"]]}
    print("\n== %-46s $%d-%d  %s" % (h, min(prices), max(prices),
                                     ", ".join("%s x%d" % (k or '-', v) for k, v in types.items())))
    for it in out[h]["items"]:
        print("     -", it)

io.open(BASE + r"\dist\batch14_samples.json", "w", encoding="utf-8").write(
    json.dumps(out, ensure_ascii=False, indent=1))
