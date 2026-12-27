# -*- coding: utf-8 -*-
"""Audit the three product-level issues before touching anything."""
import io, json, urllib.request, urllib.parse

BASE = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data"
env = dict(l.strip().split("=", 1) for l in
           io.open(r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-seo\.env",
                   encoding="utf-8-sig").read().splitlines()
           if "=" in l and not l.strip().startswith("#"))
SHOP = env["SHOPIFY_SHOP"].replace(".myshopify.com", "") + ".myshopify.com"
VER = env["SHOPIFY_API_VERSION"]
body = urllib.parse.urlencode({"grant_type": "client_credentials",
                               "client_id": env["SHOPIFY_CLIENT_ID"],
                               "client_secret": env["SHOPIFY_CLIENT_SECRET"]}).encode()
TOK = json.loads(urllib.request.urlopen(
    urllib.request.Request("https://%s/admin/oauth/access_token" % SHOP, data=body), timeout=30).read())["access_token"]


def gql(q, v=None):
    payload = json.dumps({"query": q, "variables": v or {}}).encode()
    req = urllib.request.Request("https://%s/admin/api/%s/graphql.json" % (SHOP, VER), data=payload,
                                 headers={"X-Shopify-Access-Token": TOK, "Content-Type": "application/json"})
    r = json.loads(urllib.request.urlopen(req, timeout=60).read())
    if "errors" in r:
        raise RuntimeError(json.dumps(r["errors"])[:400])
    return r


Q = """query($h:String!,$n:Int!,$after:String){ collectionByHandle(handle:$h){
 products(first:$n, after:$after){ pageInfo{hasNextPage endCursor}
  edges{ node{ id handle title status createdAt updatedAt totalInventory
    priceRangeV2{minVariantPrice{amount}} featuredMedia{preview{image{url}}}
    descriptionHtml variantsCount{count} } } } } }"""


def pull(handle, limit=250):
    out, after = [], None
    while len(out) < limit:
        d = gql(Q, {"h": handle, "n": 100, "after": after})["data"]["collectionByHandle"]["products"]
        out += [e["node"] for e in d["edges"]]
        if not d["pageInfo"]["hasNextPage"]:
            break
        after = d["pageInfo"]["endCursor"]
    return out[:limit]


res = {}
for h in ["bedroom-furniture-sets-full", "bath-pillows", "furniture-sets-wood"]:
    res[h] = pull(h, 250)
    print("\n=== %s : %d products" % (h, len(res[h])))

print("\n--- 1) duplicate titles inside bedroom-furniture-sets-full ---")
bd = res["bedroom-furniture-sets-full"]
seen = {}
for p in bd:
    seen.setdefault(p["title"].strip().lower(), []).append(p)
for t, ps in seen.items():
    if len(ps) > 1:
        print("\n  title:", ps[0]["title"][:80])
        for p in ps:
            print("    %-22s %-28s %-8s %8s inv=%-5s imgs=%s variants=%s desc=%dch created=%s" % (
                p["handle"][:22], p["id"], p["status"],
                "$" + p["priceRangeV2"]["minVariantPrice"]["amount"],
                p["totalInventory"], 1 if p["featuredMedia"] else 0,
                p["variantsCount"]["count"], len(p["descriptionHtml"] or ""), p["createdAt"][:10]))

print("\n--- 2) non-pillow items in bath-pillows ---")
for p in res["bath-pillows"]:
    if not any(k in p["title"].lower() for k in ["pillow", "cushion", "neck rest"]):
        print("    %-24s %s  %s" % (p["handle"][:24], p["id"], p["title"][:70]))

print("\n--- 3) titles with <Old SKU: ...> anywhere in store collections sampled ---")
odd = [p for p in res["furniture-sets-wood"] if "Old SKU" in p["title"]]
for p in odd:
    print("    %-24s %s  %s" % (p["handle"][:24], p["id"], p["title"][:90]))

io.open(BASE + r"\dist\product_cleanup_audit.json", "w", encoding="utf-8").write(
    json.dumps({k: [{kk: vv for kk, vv in p.items() if kk != "descriptionHtml"} for p in v]
                for k, v in res.items()}, ensure_ascii=False, indent=1))
