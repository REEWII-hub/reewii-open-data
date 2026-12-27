# -*- coding: utf-8 -*-
"""Clean product-level issues:
A) strip "<Old SKU: ...>" prefixes from titles (store-wide sweep)
B) remove clearly non-bath-pillow items from the bath-pillows collection
C) build (but do NOT apply) a de-duplication plan for the 6 duplicated bedroom-set listings
"""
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
        raise RuntimeError(json.dumps(r["errors"])[:400])
    return r


# ---------- A) sweep titles containing "<Old SKU"
SWEEP = """query($after:String){ products(first:100, after:$after, query:"title:Old SKU"){
 pageInfo{hasNextPage endCursor} edges{ node{ id handle title } } } }"""
hits, after = [], None
while True:
    d = gql(SWEEP, {"after": after})["data"]["products"]
    hits += [e["node"] for e in d["edges"] if "<Old SKU" in e["node"]["title"]]
    if not d["pageInfo"]["hasNextPage"]:
        break
    after = d["pageInfo"]["endCursor"]

PRE = re.compile(r"^\s*<\s*Old\s*SKU\s*:[^>]*>\s*", re.I)
UPD = """mutation($product:ProductUpdateInput!){ productUpdate(product:$product){
 product{ id title } userErrors{field message} } }"""

title_plan, t_ok, t_err = [], 0, 0
for p in hits:
    new = PRE.sub("", p["title"]).strip()
    new = re.sub(r"\s{2,}", " ", new)
    if not new or new == p["title"]:
        continue
    try:
        r = gql(UPD, {"product": {"id": p["id"], "title": new}})
        ue = r["data"]["productUpdate"]["userErrors"]
        got = (r["data"]["productUpdate"]["product"] or {}).get("title", "")
    except RuntimeError as e:
        print("  TITLE-FAIL", p["handle"][:30], str(e)[:100]); t_err += 1; continue
    if ue or got != new:
        print("  TITLE-FAIL", p["handle"][:30], json.dumps(ue)[:100], "|got:", got[:40]); t_err += 1
    else:
        t_ok += 1
    title_plan.append({"id": p["id"], "handle": p["handle"], "old": p["title"], "new": new})
    time.sleep(0.2)
print("A) old-SKU titles cleaned: %d, errors: %d" % (t_ok, t_err))
for x in title_plan:
    print("   %-34s %s" % (x["handle"][:34], x["new"][:80]))

# ---------- B) bath-pillows: drop items that are not bath pillows
BAD = ["kids-sensory-swivel-chair", "large-double-door-security-safe", "3-51-cubic-ft-fireproof",
       "0-23-cu-ft-top-opening", "large-double-door-coin-o", "0-27-cu-ft-dual-key-depo",
       "salon-styling-chair", "salon-mat-for-hair-stylist", "massage-salon-tattoo-chair",
       "hydraulic-salon-chair"]
Q = """query($h:String!,$n:Int!,$after:String){ collectionByHandle(handle:$h){ id
 products(first:$n, after:$after){ pageInfo{hasNextPage endCursor} edges{ node{ id handle title } } } } }"""
col = gql(Q, {"h": "bath-pillows", "n": 100, "after": None})["data"]["collectionByHandle"]
pid = col["id"]
items, after = [], None
while True:
    d = gql(Q, {"h": "bath-pillows", "n": 100, "after": after})["data"]["collectionByHandle"]["products"]
    items += [e["node"] for e in d["edges"]]
    if not d["pageInfo"]["hasNextPage"]:
        break
    after = d["pageInfo"]["endCursor"]

drop = [p for p in items if any(p["handle"].startswith(b) for b in BAD)]
REM = """mutation($id:ID!,$ids:[ID!]!){ collectionRemoveProducts(id:$id, productIds:$ids){
 job{ id } userErrors{field message} } }"""
if drop:
    ids = [p["id"] for p in drop]
    r = gql(REM, {"id": pid, "ids": ids})
    print("\nB) remove from bath-pillows:", r["data"]["collectionRemoveProducts"]["userErrors"] or "OK", len(ids))
    for p in drop:
        print("   - %-30s %s" % (p["handle"][:30], p["title"][:60]))
else:
    print("\nB) nothing to remove")

# ---------- C) bedroom duplicate plan (no writes)
D = """query($h:String!){ collectionByHandle(handle:$h){ title products(first:250){
 edges{ node{ id handle title priceRangeV2{minVariantPrice{amount}} totalInventory } } } } }"""
bd = gql(D, {"h": "bedroom-furniture-sets-full"})["data"]["collectionByHandle"]
groups = {}
for e in bd["products"]["edges"]:
    groups.setdefault(e["node"]["title"].strip().lower(), []).append(e["node"])
plan = []
for t, ps in groups.items():
    if len(ps) > 1:
        ps.sort(key=lambda p: float(p["priceRangeV2"]["minVariantPrice"]["amount"]))
        plan.append({"title": ps[0]["title"], "keep": ps[0], "draft": ps[1]})
print("\nC) bedroom duplicate pairs: %d (no writes)" % len(plan))
for x in plan:
    print("   %-56s keep $%-8s | dup $%s" % (x["title"][:56],
          x["keep"]["priceRangeV2"]["minVariantPrice"]["amount"],
          x["draft"]["priceRangeV2"]["minVariantPrice"]["amount"]))
io.open(BASE + r"\dist\product_cleanup_plan.json", "w", encoding="utf-8").write(
    json.dumps({"titles": title_plan, "removed_from_bath_pillows": [p["handle"] for p in drop],
                "bedroom_dup_plan": [{"title": x["title"], "keep": x["keep"]["id"],
                                      "draft": x["draft"]["id"]} for x in plan]},
               ensure_ascii=False, indent=1))
