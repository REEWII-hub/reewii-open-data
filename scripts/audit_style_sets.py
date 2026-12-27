# -*- coding: utf-8 -*-
"""Find style collections whose product set is byte-identical to another's (bulk-filled
duplicates), and how much of each set is shared with its own style hub."""
import http.client, io, json, ssl, collections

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
        print("GQLERR", json.dumps(d["errors"])[:240])
    return d.get("data") or {}


PREF = ["boho", "rustic", "traditional", "japandi", "industrial", "contemporary",
        "farmhouse", "minimalist", "scandinavian", "mid-century", "modern", "glam",
        "french-country", "shabby-chic"]
Q = """query($h:String!,$c:String){ collectionByHandle(handle:$h){ id
  products(first:250, after:$c){ pageInfo{hasNextPage endCursor} nodes{ id } } } }"""

sets = {}
# rebuild handle list from the full collection list
allc, cur = [], None
Q2 = """query($c:String){ collections(first:250, after:$c){ pageInfo{hasNextPage endCursor}
  nodes{ handle } } }"""
while True:
    d = gql(Q2, {"c": cur})
    allc += d["collections"]["nodes"]
    if not d["collections"]["pageInfo"]["hasNextPage"]:
        break
    cur = d["collections"]["pageInfo"]["endCursor"]
handles = [c["handle"] for c in allc
           if any(c["handle"] == p or c["handle"].startswith(p + "-") for p in PREF)]
print("style collections:", len(handles))

for h in handles:
    cur2, ids = None, set()
    while True:
        cb = gql(Q, {"h": h, "c": cur2}).get("collectionByHandle")
        if not cb:
            break
        ids |= {p["id"] for p in cb["products"]["nodes"]}
        if not cb["products"]["pageInfo"]["hasNextPage"]:
            break
        cur2 = cb["products"]["pageInfo"]["endCursor"]
    sets[h] = ids

sig = collections.defaultdict(list)
for h, s in sets.items():
    if s:
        sig[frozenset(s)].append(h)

dupe_groups = [g for g in sig.values() if len(g) > 1]
print("\nidentical-set groups:", len(dupe_groups),
      " collections involved:", sum(len(g) for g in dupe_groups))
for g in sorted(dupe_groups, key=lambda g: -len(g))[:15]:
    print("  n=%d  %s" % (len(sets[g[0]]), " == ".join(sorted(g))))

# per-style: how much of a room collection is also in that style's hub
print("\nshare with own style hub (room collections, >=10 products):")
rows = []
for h, s in sets.items():
    if not s:
        continue
    style = next((p for p in sorted(PREF, key=len, reverse=True)
                  if h == p or h.startswith(p + "-")), None)
    hub = style + "-home-furniture"
    if h == hub or hub not in sets or not sets[hub] or len(s) < 10:
        continue
    inter = len(s & sets[hub])
    rows.append((inter / len(s), h, len(s), hub))
for share, h, n, hub in sorted(rows, reverse=True)[:18]:
    print("  %.2f  %-40s n=%-4d hub=%s" % (share, h, n, hub))
