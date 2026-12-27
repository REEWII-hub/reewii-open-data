# -*- coding: utf-8 -*-
"""Sample products inside the four fall collections so the copy can be grounded in what's actually there."""
import http.client, io, json, ssl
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
    C.request("POST", "/admin/api/%s/graphql.json" % API,
              body=json.dumps({"query": q, "variables": v}).encode(), headers=H)
    d = json.loads(C.getresponse().read().decode())
    if "errors" in d:
        print("ERR", json.dumps(d["errors"])[:300])
    return d.get("data") or {}


Q = """query($h:String!,$n:Int!){ collectionByHandle(handle:$h){ title descriptionHtml
  productsCount{count}
  products(first:$n, sortKey:BEST_SELLING){ edges{ node{ title productType priceRangeV2{ minVariantPrice{ amount } } } } } } }"""
for h in ["fall-decor", "shop-fall-decor", "fall-decor-under-20", "fall-decor-20-50"]:
    c = gql(Q, {"h": h, "n": 14}).get("collectionByHandle")
    if not c:
        print(h, "MISSING"); continue
    print("\n=== %s | %s | %d items | body=%d chars" % (h, c["title"], c["productsCount"]["count"],
                                                       len(c["descriptionHtml"] or "")))
    for e in c["products"]["edges"]:
        n = e["node"]
        print("   %-62s | %-22s | %s" % (n["title"][:62], (n["productType"] or "-")[:22],
                                          n["priceRangeV2"]["minVariantPrice"]["amount"]))
