# -*- coding: utf-8 -*-
"""Map every menu item to its URL so collection merges can repoint instead of orphan."""
import http.client, io, json, ssl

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


Q = """query($c:String){ menus(first:50, after:$c){ pageInfo{hasNextPage endCursor}
  nodes{ id handle items{ id title type url
    items{ id title type url items{ id title type url items{ id title type url } } } } } } }"""
out, cur = {}, None
while True:
    d = gql(Q, {"c": cur})
    ms = d["menus"]
    for m in ms["nodes"]:
        out[m["handle"]] = m
    if not ms["pageInfo"]["hasNextPage"]:
        break
    cur = ms["pageInfo"]["endCursor"]

io.open(ROOT + r"\reewii-open-data\dist\menus-full.json", "w", encoding="utf-8").write(
    json.dumps(out, ensure_ascii=False, indent=1))


def walk(items, parent=None, depth=1, acc=None):
    acc = acc if acc is not None else []
    for it in items or []:
        acc.append((depth, parent, it["title"], it["type"], it.get("url") or ""))
        walk(it.get("items"), it["title"], depth + 1, acc)
    return acc


where = {}
for h, m in out.items():
    for depth, parent, title, ty, url in walk(m["items"]):
        if "/collections/" in url:
            handle = url.split("/collections/")[1].split("?")[0].strip("/")
            where.setdefault(handle, []).append((h, depth, title, parent))
print("collections referenced by menus:", len(where))

CHECK = ["glam-apartment-furniture", "glam-home-furniture", "glam-storage-cabinets",
         "traditional-cabinets", "glam-bookcases", "traditional-bookcases",
         "rustic-chairs", "traditional-chair", "japandi-bathroom-cabinet",
         "japandi-bathroom-furniture", "glam-dining-room-furniture",
         "traditional-dining-room-furniture", "traditional-bedroom-bench",
         "traditional-bedroom-furniture", "japandi-outdoor-bench", "rustic-end-tables",
         "glam", "japandi"]
for h in CHECK:
    refs = where.get(h, [])
    print("%-36s menu refs=%d %s" % (h, len(refs),
                                     "; ".join("%s/%s" % (r[0], r[2]) for r in refs[:3])))
