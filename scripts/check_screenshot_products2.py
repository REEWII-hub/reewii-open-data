# -*- coding: utf-8 -*-
"""Broader keyword search for the screenshot products."""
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

def q(s, n=5):
    Q = {"query": """query($q:String!,$n:Int!){ products(first:$n, query:$q){ nodes{
      title handle status
      priceRangeV2{ minVariantPrice{amount} }
      compareAtPriceRange{ minVariantCompareAtPrice{amount} } } } }""",
         "variables": {"q": s, "n": n}}
    C.request("POST", "/admin/api/%s/graphql.json" % API, headers=H, body=json.dumps(Q))
    r = json.loads(C.getresponse().read().decode())
    if "errors" in r:
        print("  ERR", json.dumps(r["errors"])[:200]); return
    for p in r["data"]["products"]["nodes"]:
        print("  %-8s p=%-8s ca=%-8s %-64s" % (p["status"],
              p["priceRangeV2"]["minVariantPrice"]["amount"],
              p["compareAtPriceRange"]["minVariantCompareAtPrice"]["amount"] or "-",
              p["title"][:64]))

for label, s in [("futon 58in", "futon"), ("basket set3", "dividend*"), ("basket set3 b", "storage basket"),
                 ("hyacinth ottoman", "hyacinth"), ("poup", "poup")]:
    print("\n##", label, "<-", s)
    q(s)
