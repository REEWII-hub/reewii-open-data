# -*- coding: utf-8 -*-
"""De-duplicate bedroom-furniture-sets-full: the higher-priced twin of each identical-titled pair
is set to DRAFT (not deleted) — reversible with one call per product."""
import io, json, time, urllib.request, urllib.parse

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
        raise RuntimeError(json.dumps(r["errors"])[:300])
    return r


D = """query{ collectionByHandle(handle:"bedroom-furniture-sets-full"){ products(first:250){
 edges{ node{ id handle title status priceRangeV2{minVariantPrice{amount}} totalInventory } } } } }"""
nodes = [e["node"] for e in gql(D)["data"]["collectionByHandle"]["products"]["edges"]]
groups = {}
for n in nodes:
    groups.setdefault(n["title"].strip().lower(), []).append(n)

UPD = """mutation($product:ProductUpdateInput!){ productUpdate(product:$product){
 product{ id status } userErrors{field message} } }"""
plan, ok, err = [], 0, 0
for t, ps in groups.items():
    live = [p for p in ps if p["status"] == "ACTIVE"]
    if len(live) < 2:
        continue
    live.sort(key=lambda p: float(p["priceRangeV2"]["minVariantPrice"]["amount"]))
    keep, drop = live[0], live[1]
    r = gql(UPD, {"product": {"id": drop["id"], "status": "DRAFT"}})
    ue = r["data"]["productUpdate"]["userErrors"]
    st = (r["data"]["productUpdate"]["product"] or {}).get("status")
    if ue or st != "DRAFT":
        print("  FAIL", drop["handle"], json.dumps(ue)[:120]); err += 1
    else:
        ok += 1
    plan.append({"title": keep["title"], "keep_id": keep["id"], "keep_handle": keep["handle"],
                 "keep_price": keep["priceRangeV2"]["minVariantPrice"]["amount"],
                 "drafted_id": drop["id"], "drafted_handle": drop["handle"],
                 "drafted_price": drop["priceRangeV2"]["minVariantPrice"]["amount"]})
    time.sleep(0.3)

print("drafted duplicates: %d, errors: %d" % (ok, err))
for p in plan:
    print("   %-54s keep $%-8s | drafted $%s" % (p["title"][:54], p["keep_price"], p["drafted_price"]))

after = [e["node"] for e in gql(D)["data"]["collectionByHandle"]["products"]["edges"]]
titles = [n["title"].strip().lower() for n in after]
print("collection now: %d products, %d distinct titles" % (len(after), len(set(titles))))
io.open(BASE + r"\dist\bedroom_dedupe_applied.json", "w", encoding="utf-8").write(
    json.dumps(plan, ensure_ascii=False, indent=1))
