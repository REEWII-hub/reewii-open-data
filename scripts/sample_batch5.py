# -*- coding: utf-8 -*-
"""Sample real products for the next batch of thin collections (titles, type, price range)."""
import io, json, re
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


HANDLES = ["new-in", "baking-mats-pans", "kitchen-fixtures", "small-kitchen-appliances",
           "candle-lamps", "drinkware-glassware", "holiday-napkins", "holiday-for-organizers",
           "holiday-occ-christmas", "holiday-occ-thanksgiving", "holiday-for-host",
           "holiday-for-her", "holiday-for-him", "party-packs"]

Q = """query($h:String!){ collectionByHandle(handle:$h){
  id title descriptionHtml
  products(first:24){ nodes{ title productType priceRangeV2{minVariantPrice{amount}} } } } }"""
out = {}
for h in HANDLES:
    r = gql(Q, {"h": h})
    c = (r.get("data") or {}).get("collectionByHandle")
    if not c:
        print("MISS", h, json.dumps(r)[:120]); continue
    nodes = c["products"]["nodes"]
    prices = [float(n["priceRangeV2"]["minVariantPrice"]["amount"]) for n in nodes
              if n["priceRangeV2"]["minVariantPrice"]["amount"]]
    types = {}
    for n in nodes:
        t = (n["productType"] or "(none)").strip()
        types[t] = types.get(t, 0) + 1
    out[h] = {"id": c["id"], "title": c["title"], "desc_chars": len(re.sub(r"<[^>]+>", "", c["descriptionHtml"] or "")),
              "n": len(nodes), "price_min": min(prices) if prices else None,
              "price_max": max(prices) if prices else None,
              "types": sorted(types.items(), key=lambda x: -x[1]),
              "sample": [n["title"] for n in nodes[:14]]}
    print("\n== %s  (%d sampled, %d chars, $%.0f-%.0f)" %
          (h, len(nodes), out[h]["desc_chars"], out[h]["price_min"] or 0, out[h]["price_max"] or 0))
    print("   types:", ", ".join("%s×%d" % (t, c) for t, c in out[h]["types"][:6]))
    for t in out[h]["sample"][:10]:
        print("   -", t[:88])
io.open(BASE + r"\dist\batch5_samples.json", "w", encoding="utf-8").write(
    json.dumps(out, ensure_ascii=False, indent=1))
