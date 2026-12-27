# -*- coding: utf-8 -*-
"""Quantify style-tag chaos: for the style root collections, how many products carry
multiple style:* tags, sit in a style collection without the matching tag, or overlap
between styles."""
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
        print("GQLERR", json.dumps(d["errors"])[:300])
    return d.get("data") or {}


STYLES = ["boho", "rustic", "traditional", "japandi", "industrial", "contemporary",
          "farmhouse", "minimalist", "scandinavian", "mid-century-modern", "modern",
          "glam", "french-country", "shabby-chic"]

PQ = """query($h:String!,$c:String){
  collectionByHandle(handle:$h){ id title productsCount{count}
    products(first:250, after:$c){ pageInfo{hasNextPage endCursor}
      nodes{ id title productType tags } } } }"""

members = {}
meta = {}
for s in STYLES:
    hs = [s, s + "-home-furniture"]
    for h in hs:
        cur = None
        total = None
        prods = {}
        while True:
            d = gql(PQ, {"h": h, "c": cur})
            cb = d.get("collectionByHandle")
            if not cb:
                break
            total = cb["productsCount"]["count"]
            for p in cb["products"]["nodes"]:
                prods[p["id"]] = p
            if not cb["products"]["pageInfo"]["hasNextPage"]:
                break
            cur = cb["products"]["pageInfo"]["endCursor"]
        if total is not None:
            members[h] = prods
            print("%-28s n=%-5s fetched=%d" % (h, total, len(prods)))

allp = {}
for h, ps in members.items():
    for pid, p in ps.items():
        allp[pid] = p
print("\nunique products across style collections:", len(allp))

style_tags = collections.Counter()
multi = []
for pid, p in allp.items():
    ts = [t for t in (p["tags"] or []) if t.lower().startswith("style:")]
    style_tags[len(ts)] += 1
    if len(ts) > 1:
        multi.append((p["title"][:60], ts))
print("style:* tag count distribution:", dict(style_tags))
print("products with 2+ style tags:", len(multi))
for t, ts in multi[:8]:
    print("   ", t, ts)

print("\ncollection occupancy (how many style collections each product sits in):")
occ = collections.Counter()
for pid in allp:
    n = sum(1 for h, ps in members.items() if pid in ps)
    occ[n] += 1
print(dict(sorted(occ.items())))

print("\npairwise jaccard (roots only, top pairs):")
roots = [h for h in members if "-home-furniture" not in h]
pairs = []
for i in range(len(roots)):
    for j in range(i + 1, len(roots)):
        a, b2 = set(members[roots[i]]), set(members[roots[j]])
        if not a or not b2:
            continue
        jac = len(a & b2) / len(a | b2)
        if jac >= 0.2:
            pairs.append((jac, roots[i], roots[j], len(a & b2)))
for jac, a, b2, inter in sorted(pairs, reverse=True)[:12]:
    print("  %.3f %s / %s  inter=%d" % (jac, a, b2, inter))

io.open(ROOT + r"\reewii-open-data\dist\style-audit.json", "w", encoding="utf-8").write(
    json.dumps({h: {pid: {"title": p["title"], "type": p["productType"], "tags": p["tags"]}
                    for pid, p in ps.items()} for h, ps in members.items()},
               ensure_ascii=False))
print("\nsaved dist\\style-audit.json")
