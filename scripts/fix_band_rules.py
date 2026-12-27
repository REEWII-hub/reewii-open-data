# -*- coding: utf-8 -*-
"""Force both fall price bands back onto their (now accurate) tag rules and verify spread."""
import http.client, io, json, ssl, time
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
        print("GQLERR", json.dumps(d["errors"])[:240])
    return d.get("data") or {}


R = {"fall-decor-under-20": "rwfall-price:under20", "fall-decor-20-50": "rwfall-price:20to50"}
for handle, tag in R.items():
    c = gql("""query($h:String!){ collectionByHandle(handle:$h){ id } }""", {"h": handle})["collectionByHandle"]
    rules = [{"column": "TAG", "relation": "EQUALS", "condition": "season:shop-fall-decor"},
             {"column": "TAG", "relation": "EQUALS", "condition": tag}]
    d = gql("""mutation($input: CollectionInput!){ collectionUpdate(input:$input){
      collection{ handle } userErrors{ field message } } }""",
            {"input": {"id": c["id"], "ruleSet": {"appliedDisjunctively": False, "rules": rules}}})
    print(handle, "->", (d.get("collectionUpdate") or {}).get("userErrors") or "OK")

time.sleep(8)
Q = """query($h:String!){ collectionByHandle(handle:$h){ productsCount{count}
  ruleSet{ rules{ column relation condition } }
  products(first:250){ edges{ node{ priceRangeV2{ minVariantPrice{ amount } } } } } } }"""
for handle in R:
    c = gql(Q, {"h": handle})["collectionByHandle"]
    ps = sorted(float(e["node"]["priceRangeV2"]["minVariantPrice"]["amount"]) for e in c["products"]["edges"])
    print("%-22s n=%-4d price %.2f - %.2f  rules: %s" % (
        handle, c["productsCount"]["count"], ps[0], ps[-1],
        " | ".join("%s %s %s" % (r["column"], r["relation"], r["condition"]) for r in c["ruleSet"]["rules"])))
