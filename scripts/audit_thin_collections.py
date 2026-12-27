# -*- coding: utf-8 -*-
"""Count candidate thin/duplicate collections for noindex (not in any menu, few products)."""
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


Q = """query($c:String){ collections(first:250, after:$c){ pageInfo{hasNextPage endCursor}
  nodes{ handle productsCount{count} } } }"""
rows, cur = [], None
while True:
    d = gql(Q, {"c": cur})
    cs = d["collections"]
    rows += [(n["handle"], n["productsCount"]["count"]) for n in cs["nodes"]]
    if not cs["pageInfo"]["hasNextPage"]:
        break
    cur = cs["pageInfo"]["endCursor"]

menus = json.load(io.open(ROOT + r"\reewii-open-data\dist\menus-full.json", encoding="utf-8"))
linked = set()


def walk(items):
    for it in items or []:
        u = it.get("url") or ""
        if "/collections/" in u:
            linked.add(u.split("/collections/")[1].split("?")[0].strip("/"))
        walk(it.get("items"))


for m in menus.values():
    walk(m["items"])

buckets = collections.Counter()
for h, n in rows:
    if n == 0: buckets["0"] += 1
    elif n < 10: buckets["1-9"] += 1
    elif n < 20: buckets["10-19"] += 1
    elif n < 50: buckets["20-49"] += 1
    else: buckets["50+"] += 1
print("collections:", len(rows), dict(buckets))
thin = [(h, n) for h, n in rows if n < 10]
print("thin (<10):", len(thin), " of which menu-linked:",
      sum(1 for h, _ in thin if h in linked))
cand = [(h, n) for h, n in thin if h not in linked]
print("noindex candidates (<10 products, not in menu):", len(cand))
for h, n in sorted(cand, key=lambda x: x[1])[:25]:
    print("   %-52s %d" % (h, n))
io.open(ROOT + r"\reewii-open-data\dist\noindex-candidates.json", "w", encoding="utf-8").write(
    json.dumps(cand, ensure_ascii=False, indent=1))
