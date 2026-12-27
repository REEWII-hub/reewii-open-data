# -*- coding: utf-8 -*-
"""Sample the next tier of template-body collections (batch 9)."""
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


HANDLES = ["party-and-celebration-party-packs-and-favors", "jar-candles-soy",
           "bedroom-furniture-sets-queen", "home-office-desks-and-workstations", "home-office",
           "dining-and-kitchen-chairs-stools-and-benches", "dressers",
           "sideboards-and-buffets-kitchen", "wall-decor-and-plaques",
           "industrial-and-area-lights", "lighted-and-neon-signs-marquee",
           "pillowcases-and-protectors", "other"]

Q = """query($h:String!){ collectionByHandle(handle:$h){ id title
  products(first:20){ nodes{ title productType priceRangeV2{minVariantPrice{amount}} } } } }"""
out = {}
for h in HANDLES:
    c = gql(Q, {"h": h})["data"]["collectionByHandle"]
    nodes = c["products"]["nodes"]
    types = collections.Counter((n["productType"] or "(none)").strip() for n in nodes)
    prices = [float(n["priceRangeV2"]["minVariantPrice"]["amount"]) for n in nodes]
    out[h] = {"id": c["id"], "title": c["title"], "types": types.most_common(),
              "min": min(prices), "max": max(prices), "sample": [n["title"] for n in nodes[:8]]}
    print("\n== %-46s $%.0f-%.0f" % (h, out[h]["min"], out[h]["max"]))
    print("   " + ", ".join("%s x%d" % (t, n) for t, n in types.most_common(5)))
    for t in out[h]["sample"][:6]:
        print("     -", t[:74])
io.open(BASE + r"\dist\template_batch9_samples.json", "w", encoding="utf-8").write(
    json.dumps(out, ensure_ascii=False, indent=1))
