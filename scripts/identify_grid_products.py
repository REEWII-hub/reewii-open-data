# -*- coding: utf-8 -*-
"""Identify the products in the user's grid screenshot and whether they carry compare-at."""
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

Q = """query($q:String!){
  products(first:15, query:$q){
    nodes{ handle title status createdAt updatedAt publishedAt
      priceRangeV2{minVariantPrice{amount} maxVariantPrice{amount}}
      compareAtPriceRange{minVariantCompareAtPrice{amount} maxVariantCompareAtPrice{amount}}
      variants(first:10){nodes{title price compareAtPrice inventoryQuantity}}
    } } }"""

for q in ['title:"3 Pieces Coffee Table Set"',
          'title:"Rattan Divided Storage Basket"',
          'title:"Water Hyacinth Round Pouf"',
          'title:"58 inch 3-in-1"']:
    C.request("POST", "/admin/api/%s/graphql.json" % API, headers=H,
              body=json.dumps({"query": Q, "variables": {"q": q}}))
    r = json.loads(C.getresponse().read().decode())
    print("\n=== ", q)
    if "errors" in r:
        print("ERR", json.dumps(r["errors"])[:300]); continue
    for p in r["data"]["products"]["nodes"]:
        print(" ", p["status"], p["handle"][:78])
        print("    ", p["title"][:110])
        print("     min=%s max=%s  CAmin=%s CAmax=%s  upd=%s pub=%s"
              % (p["priceRangeV2"]["minVariantPrice"]["amount"],
                 p["priceRangeV2"]["maxVariantPrice"]["amount"],
                 p["compareAtPriceRange"]["minVariantCompareAtPrice"]["amount"],
                 p["compareAtPriceRange"]["maxVariantCompareAtPrice"]["amount"],
                 p["updatedAt"][:10], (p["publishedAt"] or "-")[:10]))
        vs = p["variants"]["nodes"]
        print("     variants:", ", ".join("%s/%s/%s(q%s)" % (v["title"][:18], v["price"], v["compareAtPrice"], v["inventoryQuantity"]) for v in vs[:4]))
