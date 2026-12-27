# -*- coding: utf-8 -*-
"""Find duplicate listings of the same title and compare price/compare_at."""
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

Q = {"query": """query($q:String!){ products(first:20, query:$q){ nodes{
  id handle title status
  priceRangeV2{ minVariantPrice{amount} maxVariantPrice{amount} }
  compareAtPriceRange{ minVariantCompareAtPrice{amount} maxVariantCompareAtPrice{amount} }
  onlineStorePreviewUrl
  collections(first:6){ nodes{ handle } } } } }""",
     "variables": {"q": "title:*coffee table set*"}}
C.request("POST", "/admin/api/%s/graphql.json" % API, headers=H, body=json.dumps(Q))
r = json.loads(C.getresponse().read().decode())
if "errors" in r:
    print(json.dumps(r["errors"])[:600])
for p in r["data"]["products"]["nodes"]:
    pr = p["priceRangeV2"]["minVariantPrice"]["amount"]
    ca = p["compareAtPriceRange"]["minVariantCompareAtPrice"]["amount"]
    cols = ",".join(c["handle"] for c in p["collections"]["nodes"])
    print("%-9s price=%-8s ca=%-8s %-60s | %s" % (p["status"], pr, ca, p["title"][:60], cols))
