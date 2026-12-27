# -*- coding: utf-8 -*-
"""Overlap matrix across the style x room collections (do they all point at the same 48 items?)."""
import io, json, itertools, urllib.request, urllib.parse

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
    r = json.loads(urllib.request.urlopen(req, timeout=90).read())
    if "errors" in r:
        raise RuntimeError(json.dumps(r["errors"])[:400])
    return r


H = ["farmhouse-kitchen-furniture", "farmhouse-dining-room-furniture",
     "contemporary-kitchen-furniture", "contemporary-dining-room-furniture",
     "mid-century-modern-kitchen-furniture", "mid-century-modern-dining-room-furniture",
     "farmhouse-home-furniture", "contemporary-home-furniture",
     "mid-century-modern-home-furniture"]
Q = """query($h:String!){ collectionByHandle(handle:$h){ handle title productsCount{count}
 products(first:100){nodes{id title}} } }"""

data = {}
for h in H:
    c = gql(Q, {"h": h})["data"]["collectionByHandle"]
    if not c:
        print("MISSING", h); continue
    ids = [p["id"] for p in c["products"]["nodes"]]
    data[h] = {"ids": ids, "n": c["productsCount"]["count"],
               "titles": [p["title"] for p in c["products"]["nodes"]]}

print("\n%-42s %s" % ("handle", "n / sampled"))
for h, d in data.items():
    print("%-42s %4d / %d" % (h, d["n"], len(d["ids"])))

print("\npairwise overlap (sample of up to 100 each)")
ks = list(data)
for a, b in itertools.combinations(ks, 2):
    A, B = set(data[a]["ids"]), set(data[b]["ids"])
    if not A or not B:
        continue
    inter = A & B
    pct = 100.0 * len(inter) / min(len(A), len(B))
    if pct >= 30:
        print("  %-40s ~ %-40s %3d/%3d = %2.0f%%" % (a[:40], b[:40], len(inter), min(len(A), len(B)), pct))

print("\nsample titles farmhouse-dining-room-furniture:")
for t in data.get("farmhouse-dining-room-furniture", {}).get("titles", [])[:8]:
    print("   ", t[:90])
print("sample titles mid-century-modern-kitchen-furniture:")
for t in data.get("mid-century-modern-kitchen-furniture", {}).get("titles", [])[:8]:
    print("   ", t[:90])

io.open(r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data\dist\style_overlap.json",
        "w", encoding="utf-8").write(json.dumps(
            {k: {"n": v["n"], "ids": v["ids"]} for k, v in data.items()}, ensure_ascii=False, indent=1))
