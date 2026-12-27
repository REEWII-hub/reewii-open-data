# -*- coding: utf-8 -*-
"""Search near-duplicate listings: '2-Tier Round Rattan' vs '2 Tier Round Rattan'."""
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

Q = """query($q:String!,$c:String){
  products(first:50, query:$q, after:$c){
    pageInfo{hasNextPage endCursor}
    nodes{ handle status title createdAt updatedAt
      priceRangeV2{minVariantPrice{amount}}
      compareAtPriceRange{minVariantCompareAtPrice{amount}}
      variants(first:5){nodes{price compareAtPrice inventoryQuantity}}
    } } }"""


def run(q):
    print("\n=== ", q)
    cur = None
    total = 0
    for _ in range(4):
        C.request("POST", "/admin/api/%s/graphql.json" % API, headers=H,
                  body=json.dumps({"query": Q, "variables": {"q": q, "c": cur}}))
        r = json.loads(C.getresponse().read().decode())
        if "errors" in r:
            print("ERR", json.dumps(r["errors"])[:400]); return
        d = r["data"]["products"]
        for p in d["nodes"]:
            total += 1
            print("  %-8s price=%-8s CA=%-8s q=%-5s upd=%s %s | %s"
                  % (p["status"], p["priceRangeV2"]["minVariantPrice"]["amount"],
                     p["compareAtPriceRange"]["minVariantCompareAtPrice"]["amount"],
                     ",".join(str(v["inventoryQuantity"]) for v in p["variants"]["nodes"][:2]),
                     p["updatedAt"][:10], p["title"][:70], p["handle"][:45]))
        if not d["pageInfo"]["hasNextPage"]:
            break
        cur = d["pageInfo"]["endCursor"]
    print("  count:", total)


run("2-Tier Round Rattan Coffee End Side")
run("3 Pieces Coffee Table Set")
