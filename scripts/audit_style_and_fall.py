# -*- coding: utf-8 -*-
"""Measure the fall series and every shop-by-style collection: sizes, overlap, product types."""
import http.client, io, json, os, ssl, time

ROOT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat"
DIST = os.path.join(ROOT, "reewii-open-data", "dist")
env = {}
for l in io.open(ROOT + r"\reewii-seo\.env", encoding="utf-8-sig").read().splitlines():
    if "=" in l:
        k, v = l.split("=", 1); env[k.strip()] = v.strip().strip('"')
SHOP = env["SHOPIFY_SHOP"].replace(".myshopify.com", "") + ".myshopify.com"
API = env["SHOPIFY_API_VERSION"]
CTX = ssl.create_default_context(); CTX.check_hostname = False; CTX.verify_mode = ssl.CERT_NONE


def conn():
    C = http.client.HTTPSConnection("127.0.0.1", 7890, context=CTX, timeout=180)
    C.set_tunnel(SHOP, 443)
    b = ("grant_type=client_credentials&client_id=%s&client_secret=%s"
         % (env["SHOPIFY_CLIENT_ID"], env["SHOPIFY_CLIENT_SECRET"])).encode()
    C.request("POST", "/admin/oauth/access_token", body=b,
              headers={"Content-Type": "application/x-www-form-urlencoded"})
    tok = json.loads(C.getresponse().read().decode())["access_token"]
    return C, {"X-Shopify-Access-Token": tok, "Content-Type": "application/json"}


C, H = conn()


def gql(q, v):
    C.request("POST", "/admin/api/%s/graphql.json" % API,
              body=json.dumps({"query": q, "variables": v}).encode(), headers=H)
    d = json.loads(C.getresponse().read().decode())
    if "errors" in d:
        print("ERR", json.dumps(d["errors"], ensure_ascii=False)[:300])
    return d.get("data") or {}


LIST_Q = """query($c:String){ collections(first:250, after:$c, sortKey:TITLE){ pageInfo{hasNextPage endCursor}
  nodes{ handle title productsCount{count} } } }"""


def all_collections():
    out, cur = [], None
    while True:
        d = gql(LIST_Q, {"c": cur})
        if not d.get("collections"):
            print("collection list failed"); break
        out += d["collections"]["nodes"]
        if not d["collections"]["pageInfo"]["hasNextPage"]:
            break
        cur = d["collections"]["pageInfo"]["endCursor"]
    return out


PROD_Q = """query($id:ID!, $c:String){ collection(id:$id){ products(first:100, after:$c){
  pageInfo{hasNextPage endCursor} nodes{ id title productType tags } } } }"""


def products(cid, cap=1200):
    out, cur = [], None
    while True:
        d = gql(PROD_Q, {"id": cid, "c": cur})
        col = (d.get("collection") or {})
        if not col:
            break
        p = col["products"]
        out += p["nodes"]
        if not p["pageInfo"]["hasNextPage"] or len(out) >= cap:
            break
        cur = p["pageInfo"]["endCursor"]
    return out


COLS = all_collections()
print("total collections on store:", len(COLS))
by_h = {c["handle"]: c for c in COLS}

STYLE_KEYS = ["boho", "glam", "rustic", "modern", "japandi", "traditional", "industrial",
              "minimalist", "farmhouse", "contemporary", "scandinavian", "french", "shabby", "mid-century"]

print("\n--- shop-by-style candidates (handle contains a style word) ---")
style_handles = sorted(h for h in by_h if any(k in h for k in STYLE_KEYS))
for h in style_handles:
    print("%-56s %5d" % (h, by_h[h]["productsCount"]["count"]))

FALL = ["fall-decor", "shop-fall-decor", "fall-decor-under-20", "fall-decor-20-50"]
print("\n--- fall series ---")
for h in FALL:
    c = by_h.get(h)
    print("%-28s %s" % (h, "%d items" % c["productsCount"]["count"] if c else "MISSING"))

watch = FALL + style_handles
dump = {}
for h in watch:
    c = by_h.get(h)
    if not c:
        continue
    d = gql("""query($h:String!){ collectionByHandle(handle:$h){ id } }""", {"h": h})
    cid = ((d.get("collectionByHandle") or {}).get("id"))
    if not cid:
        continue
    ps = products(cid)
    dump[h] = {"count": len(ps),
               "ids": [p["id"] for p in ps],
               "types": sorted({(p["productType"] or "-") for p in ps}),
               "titles": [p["title"] for p in ps]}
    print("fetched %-50s %d" % (h, len(ps)))

for h, v in dump.items():
    print("\n=== %s (%d) types=%s" % (h, v["count"], ", ".join(v["types"][:8])))
    for t in v["titles"][:8]:
        print("   - " + t[:96])

# overlap: fall series
print("\n--- fall series overlap (shared / union) ---")
for i, a in enumerate(FALL):
    for b in FALL[i + 1:]:
        if a in dump and b in dump:
            sa, sb = set(dump[a]["ids"]), set(dump[b]["ids"])
            print("%-24s vs %-24s shared=%4d  %.2f" % (a, b, len(sa & sb), len(sa & sb) / max(1, len(sa | sb))))

# overlap: style collections against each other, only report > 0.30
print("\n--- style overlap pairs with jaccard > 0.30 ---")
hs = [h for h in style_handles if h in dump]
for i, a in enumerate(hs):
    for b in hs[i + 1:]:
        sa, sb = set(dump[a]["ids"]), set(dump[b]["ids"])
        j = len(sa & sb) / max(1, len(sa | sb))
        if j > 0.30 and len(sa) > 5 and len(sb) > 5:
            print("%-46s vs %-46s  shared=%4d  jac=%.2f" % (a, b, len(sa & sb), j))

json.dump(dump, io.open(os.path.join(DIST, "style-fall-audit.json"), "w", encoding="utf-8"),
          ensure_ascii=False)
print("\nsaved dist/style-fall-audit.json")
