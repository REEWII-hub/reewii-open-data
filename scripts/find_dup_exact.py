# -*- coding: utf-8 -*-
"""Search all listings whose title starts with '3 Pieces Coffee Table Set' and print price/compare-at."""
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

def q(strq, first=50):
    Q = {"query": """query($q:String!,$n:Int!){ products(first:$n, query:$q){ nodes{
      id handle title status
      priceRangeV2{ minVariantPrice{amount} }
      compareAtPriceRange{ minVariantCompareAtPrice{amount} }
      collections(first:8){ nodes{ handle } } } } }""",
         "variables": {"q": strq, "n": first}}
    C.request("POST", "/admin/api/%s/graphql.json" % API, headers=H, body=json.dumps(Q))
    r = json.loads(C.getresponse().read().decode())
    if "errors" in r:
        print("ERR", json.dumps(r["errors"])[:400]); return []
    return r["data"]["products"]["nodes"]

for term in ['"3 Pieces Coffee Table Set"', 'title:rattan*end*table*', 'title:"2-Tier Round Rattan"']:
    print("\n### query:", term)
    seen = set()
    for p in q(term):
        if p["handle"] in seen: continue
        seen.add(p["handle"])
        print("  %-8s %-8s %-8s %-58s | %s" % (p["status"],
              p["priceRangeV2"]["minVariantPrice"]["amount"],
              p["compareAtPriceRange"]["minVariantCompareAtPrice"]["amount"] or "-",
              p["title"][:58], ",".join(c["handle"] for c in p["collections"]["nodes"])[:70]))
