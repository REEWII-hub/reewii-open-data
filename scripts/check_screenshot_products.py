# -*- coding: utf-8 -*-
"""Compare live prices of the products in the user's screenshot against what the screenshot showed."""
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

def q(s):
    Q = {"query": """query($q:String!){ products(first:3, query:$q){ nodes{
      title status
      priceRangeV2{ minVariantPrice{amount} }
      compareAtPriceRange{ minVariantCompareAtPrice{amount} }
      updatedAt } } }""", "variables": {"q": s}}
    C.request("POST", "/admin/api/%s/graphql.json" % API, headers=H, body=json.dumps(Q))
    r = json.loads(C.getresponse().read().decode())
    if "errors" in r:
        print("ERR", json.dumps(r["errors"])[:300]); return
    for p in r["data"]["products"]["nodes"]:
        print("  %-8s price=%-8s ca=%-8s upd=%s | %s" % (
            p["status"], p["priceRangeV2"]["minVariantPrice"]["amount"],
            p["compareAtPriceRange"]["minVariantCompareAtPrice"]["amount"] or "-",
            p["updatedAt"][:10], p["title"][:70]))

TESTS = {
    "screenshot $307.71 futon": 'title:"58 inch 3-in-1 Upholstered Futon Sofa"',
    "screenshot $68.86 basket": 'title:"Rattan Divided Storage Basket"',
    "screenshot $81.19 ottoman": 'title:"14inch Natural Water Hyacinth Round Poup Ottomans"',
}
for label, s in TESTS.items():
    print("\n##", label)
    q(s)
