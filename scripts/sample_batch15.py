# -*- coding: utf-8 -*-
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
    return json.loads(urllib.request.urlopen(req, timeout=60).read())


Q = """query($h:String!,$n:Int!){ collectionByHandle(handle:$h){ title
 products(first:$n){ edges{ node{ title productType priceRangeV2{minVariantPrice{amount}} } } } } }"""

HANDLES = ["novelty-lamps-salt", "novelty-lamps-disco", "bedroom-furniture-sets-full",
           "path-and-post-lights-umbrella", "doormats", "security-and-flood-lights-spotlight",
           "accent-tables", "games-and-tables", "security-and-flood-lights-flood",
           "greenhouses-and-raised-beds", "pendant-drops-and-finials", "furniture-sets-wood"]

out = {}
for h in HANDLES:
    c = gql(Q, {"h": h, "n": 14})["data"]["collectionByHandle"]
    if not c:
        print("MISSING", h); continue
    edges = c["products"]["edges"]
    prices = [float(e["node"]["priceRangeV2"]["minVariantPrice"]["amount"]) for e in edges]
    types = {}
    for e in edges:
        types[e["node"]["productType"]] = types.get(e["node"]["productType"], 0) + 1
    print("\n== %-44s $%d-%d  %s" % (h, min(prices), max(prices),
                                     ", ".join("%s x%d" % (k or '-', v) for k, v in types.items())))
    out[h] = {"items": [e["node"]["title"][:85] for e in edges], "types": types,
              "prices": [min(prices), max(prices)]}
    for e in edges:
        print("     -", e["node"]["title"][:85])

io.open(BASE + r"\dist\batch15_samples.json", "w", encoding="utf-8").write(
    json.dumps(out, ensure_ascii=False, indent=1))
