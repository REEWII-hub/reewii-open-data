# -*- coding: utf-8 -*-
"""Inspect rule sets and price spread of the four fall collections."""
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
        print("ERR", json.dumps(d["errors"])[:400])
    return d.get("data") or {}


Q = """query($h:String!){ collectionByHandle(handle:$h){ id handle title
  ruleSet{ appliedDisjunctively rules{ column relation condition } }
  productsCount{count}
  products(first:250){ edges{ node{ id priceRangeV2{ minVariantPrice{ amount } } } } } } }"""
sets = {}
for h in ["fall-decor", "shop-fall-decor", "fall-decor-under-20", "fall-decor-20-50"]:
    c = gql(Q, {"h": h}).get("collectionByHandle")
    if not c:
        print(h, "MISSING"); continue
    rs = c["ruleSet"]
    print("\n=== %s (%d)" % (h, c["productsCount"]["count"]))
    print("   disjunctive:", rs["appliedDisjunctively"])
    for r in rs["rules"]:
        print("   rule:", r["column"], r["relation"], r["condition"])
    ids = [e["node"]["id"] for e in c["products"]["edges"]]
    prices = sorted(float(e["node"]["priceRangeV2"]["minVariantPrice"]["amount"]) for e in c["products"]["edges"])
    if prices:
        print("   price min/med/max: %.2f / %.2f / %.2f" % (prices[0], prices[len(prices)//2], prices[-1]))
        over = sum(1 for p in prices if p >= 20)
        print("   >=20: %d  <20: %d  (of %d sampled)" % (over, len(prices)-over, len(prices)))
    sets[h] = set(ids)
    print("   id:", c["id"])

if "fall-decor" in sets and "shop-fall-decor" in sets:
    a, bb = sets["fall-decor"], sets["shop-fall-decor"]
    print("\nfall-decor vs shop-fall-decor: n=%d/%d overlap=%d jaccard=%.3f"
          % (len(a), len(bb), len(a & bb), len(a & bb) / float(len(a | bb) or 1)))
