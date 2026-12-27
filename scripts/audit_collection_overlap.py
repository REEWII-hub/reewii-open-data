# -*- coding: utf-8 -*-
"""Read-only audit: which collections hold the same products (near-duplicate pages) and
which collections are mislabeled (dominant product type contradicts the collection name).
"""
import http.client, io, itertools, json, ssl

ROOT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat"
OUT = ROOT + r"\reewii-open-data\dist"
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
    C.request("POST", "/admin/api/%s/graphql.json" % API, headers=H,
              body=json.dumps({"query": q, "variables": v}))
    return json.loads(C.getresponse().read().decode())


rows = json.loads(io.open(OUT + r"\thin_collections_remaining.json", encoding="utf-8").read())
HANDLES = [r["handle"] for r in rows]

Q = """query($h:String!){
  collectionByHandle(handle:$h){ handle title productsCount{count}
    products(first:250){ nodes{ id productType } } } }"""

data = {}
for h in HANDLES:
    r = gql(Q, {"h": h})
    c = (r.get("data") or {}).get("collectionByHandle")
    if not c:
        continue
    ids = [p["id"] for p in c["products"]["nodes"]]
    types = {}
    for p in c["products"]["nodes"]:
        t = p["productType"] or "(none)"
        types[t] = types.get(t, 0) + 1
    data[h] = {"title": c["title"], "n": c["productsCount"]["count"], "ids": set(ids),
               "types": types}

print("collections sampled:", len(data))

# 1. near-duplicate product sets
pairs = []
for a, b2 in itertools.combinations(sorted(data), 2):
    A, B = data[a]["ids"], data[b2]["ids"]
    if not A or not B:
        continue
    inter = len(A & B)
    cov = inter / min(len(A), len(B))
    if cov >= 0.8 and inter >= 5:
        pairs.append((round(cov, 3), inter, len(A), len(B), a, b2))
pairs.sort(reverse=True)
print("\n== near-duplicate collections (>=80%% of the smaller set shared) ==")
for cov, inter, na, nb, a, b2 in pairs:
    print("  %.2f  %3d shared  (%d vs %d)  %s  <->  %s" % (cov, inter, na, nb, a, b2))

# 2. mislabeled: dominant type words absent from the handle
print("\n== dominant product type vs collection name ==")
for h, d in sorted(data.items()):
    if not d["types"]:
        continue
    top, cnt = max(d["types"].items(), key=lambda kv: kv[1])
    tot = sum(d["types"].values())
    share = cnt / tot
    name_words = h.replace("-", " ")
    tw = [w for w in top.lower().replace("&", " ").replace("/", " ").split() if len(w) > 3]
    if share >= 0.5 and tw and not any(w in name_words for w in tw):
        print("  %-38s %-30s %d/%d (%.0f%%)" % (h, top[:30], cnt, tot, share * 100))

io.open(OUT + r"\collection_overlap_audit.json", "w", encoding="utf-8").write(json.dumps(
    {"pairs": pairs, "meta": {h: {"n": d["n"], "types": d["types"]} for h, d in data.items()}},
    ensure_ascii=False, indent=1))
