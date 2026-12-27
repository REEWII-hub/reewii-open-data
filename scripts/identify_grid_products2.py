# -*- coding: utf-8 -*-
"""Look up products by handle + broad keyword, print price/compare-at."""
import http.client, io, json, ssl, sys

ROOT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat"
env = {}
for l in io.open(ROOT + r"\reewii-seo\.env", encoding="utf-8-sig").read().splitlines():
    if "=" in l:
        k, v = l.split("=", 1); env[k.strip()] = v.strip().strip('"')
SHOP = env["SHOPIFY_SHOP"].replace(".myshopify.com", "") + ".myshopify.com"
API = env["SHOPIFY_API_VERSION"]
CTX = ssl.create_default_context(); CTX.check_hostname = False; CTX.verify_mode = ssl.CERT_NONE
import rwsock; C = rwsock.connect(SHOP, CTX)
b = ("grant_type=client_credentials&client_id=%s&client_secret=%s"
     % (env["SHOPIFY_CLIENT_ID"], env["SHOPIFY_CLIENT_SECRET"])).encode()
C.request("POST", "/admin/oauth/access_token", body=b,
          headers={"Content-Type": "application/x-www-form-urlencoded"})
tok = json.loads(C.getresponse().read().decode())["access_token"]
H = {"X-Shopify-Access-Token": tok, "Content-Type": "application/json"}


def gql(q, v):
    C.request("POST", "/admin/api/%s/graphql.json" % API, headers=H,
              body=json.dumps({"query": q, "variables": v}))
    return json.loads(C.getresponse().read().decode())


BODY = """handle status title createdAt updatedAt
      priceRangeV2{minVariantPrice{amount}}
      compareAtPriceRange{minVariantCompareAtPrice{amount} maxVariantCompareAtPrice{amount}}
      variants(first:10){nodes{title price compareAtPrice inventoryQuantity}}"""

# 1) handle lookups
handles = [
 "3-pieces-coffee-table-set-for-living-room-2-tier-round-rattan-coffee-end-side-table-boho-living-room-table-set-office",
]
print("=== handle lookups")
for h in handles:
    r = gql("query($h:String!){product(handle:$h){%s}}" % BODY, {"h": h})
    p = (r.get("data") or {}).get("product")
    if not p:
        print("  not found", h[:50], r.get("errors")); continue
    print("  %s | %s | min=%s CA=%s/%s upd=%s" % (p["status"], p["title"][:90],
          p["priceRangeV2"]["minVariantPrice"]["amount"],
          p["compareAtPriceRange"]["minVariantCompareAtPrice"]["amount"],
          p["compareAtPriceRange"]["maxVariantCompareAtPrice"]["amount"], p["updatedAt"][:10]))
    for v in p["variants"]["nodes"]:
        print("     var:", v["title"][:30], v["price"], v["compareAtPrice"], "q=", v["inventoryQuantity"])

# 2) broad keyword search, look for 139.19
print("\n=== keyword: coffee table set")
r = gql("query($q:String!){products(first:25, query:$q){nodes{%s}}}" % BODY,
        {"q": "coffee table set"})
nodes = ((r.get("data") or {}).get("products") or {}).get("nodes") or []
for p in nodes:
    print("  %-9s %-8s CA=%-8s %s" % (p["status"],
          p["priceRangeV2"]["minVariantPrice"]["amount"],
          p["compareAtPriceRange"]["minVariantCompareAtPrice"]["amount"],
          p["title"][:80]))
print("total", len(nodes))
