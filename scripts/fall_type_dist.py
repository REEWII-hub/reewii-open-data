# -*- coding: utf-8 -*-
"""Product-type distribution of the three fall collections (grounds the copy)."""
import http.client, io, json, ssl, collections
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


def gql(q, v=None):
    C.request("POST", "/admin/api/%s/graphql.json" % API,
              body=json.dumps({"query": q, "variables": v or {}}).encode(), headers=H)
    d = json.loads(C.getresponse().read().decode())
    if "errors" in d:
        print("ERR", json.dumps(d["errors"])[:300])
    return d.get("data") or {}


Q = """query($h:String!,$after:String){ collectionByHandle(handle:$h){ products(first:250, after:$after){
  pageInfo{hasNextPage endCursor} edges{ node{ productType title
  priceRangeV2{ minVariantPrice{ amount } } } } } } }"""
for h in ["fall-decor", "fall-decor-under-20", "fall-decor-20-50"]:
    types = collections.Counter(); prices = []; titles = []
    after = None
    while True:
        d = gql(Q, {"h": h, "after": after})["collectionByHandle"]["products"]
        for e in d["edges"]:
            n = e["node"]
            types[n["productType"] or "(none)"] += 1
            prices.append(float(n["priceRangeV2"]["minVariantPrice"]["amount"]))
            titles.append(n["title"])
        if not d["pageInfo"]["hasNextPage"]:
            break
        after = d["pageInfo"]["endCursor"]
    print("\n=== %s  n=%d  price %.2f-%.2f" % (h, len(prices), min(prices), max(prices)))
    for t, c in types.most_common(12):
        print("   %-28s %d" % (t, c))
    if h == "fall-decor":
        print("   sample titles:", " | ".join(t[:40] for t in titles[:12]))
