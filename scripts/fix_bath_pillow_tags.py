# -*- coding: utf-8 -*-
"""bath-pillows is a smart collection keyed on TAG = bath_textile_bathpillow.
The 10 stray items are mis-tagged -> strip that tag from them (reversible, product stays published)."""
import io, json, re, time, urllib.request, urllib.parse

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


TAG = "bath_textile_bathpillow"
Q = """query($after:String){ products(first:100, after:$after, query:"tag:%s"){
 pageInfo{hasNextPage endCursor} edges{ node{ id handle title tags } } } }""" % TAG
items, after = [], None
while True:
    d = gql(Q, {"after": after})["data"]["products"]
    items += [e["node"] for e in d["edges"]]
    if not d["pageInfo"]["hasNextPage"]:
        break
    after = d["pageInfo"]["endCursor"]
print("products carrying the tag:", len(items))

BAD = ["kids-sensory-swivel-chair", "large-double-door-security-safe", "3-51-cubic-ft-fireproof",
       "0-23-cu-ft-top-opening", "large-double-door-coin-o", "0-27-cu-ft-dual-key-depo",
       "salon-styling-chair", "salon-mat-for-hair-stylist", "massage-salon-tattoo-chair",
       "hydraulic-salon-chair"]
targets = [p for p in items if any(p["handle"].startswith(b) for b in BAD)]
print("stray items found:", len(targets))

UPD = """mutation($product:ProductUpdateInput!){ productUpdate(product:$product){
 product{ id handle tags } userErrors{field message} } }"""
plan, ok, err = [], 0, 0
for p in targets:
    keep = [t for t in p["tags"] if t != TAG]
    r = gql(UPD, {"product": {"id": p["id"], "tags": keep}})
    ue = r["data"]["productUpdate"]["userErrors"]
    got = (r["data"]["productUpdate"]["product"] or {}).get("tags", [])
    if ue or TAG in got:
        print("  FAIL", p["handle"][:30], json.dumps(ue)[:100]); err += 1
    else:
        ok += 1
    plan.append({"id": p["id"], "handle": p["handle"], "title": p["title"], "tags_left": keep})
    time.sleep(0.2)

print("tag stripped: %d, errors: %d" % (ok, err))
left = gql(Q, {"after": None})["data"]["products"]["edges"]
print("tag now on", len(left), "products (first page)")
io.open(BASE + r"\dist\bath_pillow_tag_fix.json", "w", encoding="utf-8").write(
    json.dumps(plan, ensure_ascii=False, indent=1))
