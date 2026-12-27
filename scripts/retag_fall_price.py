# -*- coding: utf-8 -*-
"""Rebuild the rwfall-price tags from real min variant price, then point both bands back at tag rules."""
import http.client, io, json, ssl, sys, time
ROOT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat"
env = {}
for l in io.open(ROOT + r"\reewii-seo\.env", encoding="utf-8-sig").read().splitlines():
    if "=" in l:
        k, v = l.split("=", 1); env[k.strip()] = v.strip().strip('"')
SHOP = env["SHOPIFY_SHOP"].replace(".myshopify.com", "") + ".myshopify.com"
API = env["SHOPIFY_API_VERSION"]
CTX = ssl.create_default_context(); CTX.check_hostname = False; CTX.verify_mode = ssl.CERT_NONE
APPLY = "--apply" in sys.argv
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
        print("GQLERR", json.dumps(d["errors"])[:300])
    return d.get("data") or {}


PROD = """query($after:String){ products(first:100, after:$after, query:"tag:'season:shop-fall-decor'"){
  pageInfo{hasNextPage endCursor} edges{ node{ id title tags
  priceRangeV2{ minVariantPrice{ amount } } } } } }"""
prods, after = [], None
while True:
    d = gql(PROD, {"after": after})["products"]
    for e in d["edges"]:
        n = e["node"]
        prods.append({"id": n["id"], "title": n["title"], "tags": n["tags"],
                      "min": float(n["priceRangeV2"]["minVariantPrice"]["amount"]),
                      "amount": n["priceRangeV2"]["minVariantPrice"]["amount"]})
    if not d["pageInfo"]["hasNextPage"]:
        break
    after = d["pageInfo"]["endCursor"]
print("fall products:", len(prods))

TAGS = {"rwfall-price:under20", "rwfall-price:20to50", "rwfall-price:50plus"}


def wanted(p):
    if p["min"] < 20:
        return "rwfall-price:under20"
    if p["min"] < 50:
        return "rwfall-price:20to50"
    return "rwfall-price:50plus"


todo = []
for p in prods:
    have = set(t for t in p["tags"] if t in TAGS)
    want = wanted(p)
    if have != {want}:
        todo.append((p, have, want))
print("need retag:", len(todo))
for p, have, want in todo[:15]:
    print("   %-52s %.2f  %s -> %s" % (p["title"][:52], p["min"], sorted(have) or "-", want))

if APPLY:
    done = 0
    for p, have, want in todo:
        rm = [t for t in have if t != want]
        if rm:
            gql("""mutation($id:ID!,$t:[String!]!){ tagsRemove(id:$id, tags:$t){ userErrors{ message } } }""",
                {"id": p["id"], "t": rm})
        if want not in have:
            gql("""mutation($id:ID!,$t:[String!]!){ tagsAdd(id:$id, tags:$t){ userErrors{ message } } }""",
                {"id": p["id"], "t": [want]})
        done += 1
        if done % 25 == 0:
            print("   retagged", done, "/", len(todo))
        time.sleep(0.12)
    print("retagged:", done)

    # rules back to tag based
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
    for handle in R:
        n = gql("""query($h:String!){ collectionByHandle(handle:$h){ productsCount{count} } }""",
                {"h": handle})["collectionByHandle"]["productsCount"]["count"]
        print("count", handle, "=", n)
