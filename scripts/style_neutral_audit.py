# -*- coding: utf-8 -*-
"""How many style collections does each product sit in? Plus fall-series samples."""
import http.client, io, json, os, ssl, time
from collections import defaultdict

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


def gql(q, v=None, tries=3):
    global C, H
    for i in range(tries):
        try:
            C.request("POST", "/admin/api/%s/graphql.json" % API,
                      body=json.dumps({"query": q, "variables": v}).encode(), headers=H)
            d = json.loads(C.getresponse().read().decode())
            if "errors" in d:
                print("ERR", json.dumps(d["errors"], ensure_ascii=False)[:200])
            return d.get("data") or {}
        except Exception as e:
            print("retry", type(e).__name__); time.sleep(2); C, H = conn()
    return {}


STYLE = ["boho", "glam", "rustic", "modern", "japandi", "traditional", "industrial",
         "minimalist", "farmhouse", "contemporary", "scandinavian", "french-country",
         "shabby-chic", "mid-century"]


def style_of(h):
    for s in STYLE:
        if h == s or h.startswith(s + "-"):
            return s
    return None


LQ = """query($c:String){ collections(first:250, after:$c, sortKey:TITLE){ pageInfo{hasNextPage endCursor}
  nodes{ handle title productsCount{count} } } }"""
rows, cur = [], None
while True:
    d = gql(LQ, {"c": cur})
    c = d.get("collections") or {}
    rows += c.get("nodes", [])
    if not c or not c["pageInfo"]["hasNextPage"]:
        break
    cur = c["pageInfo"]["endCursor"]

style_cols = [r for r in rows if style_of(r["handle"])]
print("style collections:", len(style_cols))
PQ = """query($id:ID!, $c:String){ collection(id:$id){ products(first:100, after:$c){
  pageInfo{hasNextPage endCursor} nodes{ id title productType } } } }"""
IDQ = """query($h:String!){ collectionByHandle(handle:$h){ id } }"""

prod_styles = defaultdict(set)
prod_title = {}
col_counts = {}
t0 = time.time()
for i, r in enumerate(style_cols):
    h = r["handle"]
    d = gql(IDQ, {"h": h})
    cid = (d.get("collectionByHandle") or {}).get("id")
    if not cid:
        continue
    ids, cur2 = [], None
    while True:
        d = gql(PQ, {"id": cid, "c": cur2})
        p = (d.get("collection") or {}).get("products")
        if not p:
            break
        for n in p["nodes"]:
            ids.append(n["id"]); prod_title[n["id"]] = (n["title"], n["productType"])
        if not p["pageInfo"]["hasNextPage"]:
            break
        cur2 = p["pageInfo"]["endCursor"]
    col_counts[h] = len(ids)
    st = style_of(h)
    for pid in ids:
        prod_styles[pid].add(st)
    if i % 25 == 0:
        print("  %d/%d  %s (%d)  %.0fs" % (i, len(style_cols), h, len(ids), time.time() - t0))

print("\nproducts touched by style collections:", len(prod_styles))
dist = defaultdict(int)
for pid, sts in prod_styles.items():
    dist[len(sts)] += 1
print("\n--- how many styles each product sits in ---")
for k in sorted(dist):
    print("  %d style(s): %5d products" % (k, dist[k]))

neutral = {pid for pid, sts in prod_styles.items() if len(sts) >= 4}
print("\nproducts in 4+ style collections (style-neutral): %d" % len(neutral))

print("\n--- per collection: share of style-neutral products ---")
worst = []
for h, n in sorted(col_counts.items()):
    pass
# recompute per collection from saved mapping requires per-col ids; do a compact second pass on top offenders
json.dump({"product_style_count": {pid: len(s) for pid, s in prod_styles.items()},
           "col_counts": col_counts,
           "titles": {pid: prod_title[pid] for pid in prod_title}},
          io.open(os.path.join(DIST, "style-neutral.json"), "w", encoding="utf-8"), ensure_ascii=False)

print("\n--- fall series samples ---")
FQ = """query($h:String!){ collectionByHandle(handle:$h){ productsCount{count}
  products(first:12){ nodes{ title productType } } } }"""
for h in ["fall-decor", "shop-fall-decor", "fall-decor-under-20", "fall-decor-20-50"]:
    d = gql(FQ, {"h": h}).get("collectionByHandle")
    if not d:
        print("\n%-22s MISSING" % h); continue
    print("\n%-22s %d items" % (h, d["productsCount"]["count"]))
    for n in d["products"]["nodes"]:
        print("   [%s] %s" % ((n["productType"] or "-")[:20], n["title"][:86]))
