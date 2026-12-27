# -*- coding: utf-8 -*-
"""Count menu items recursively: how many collection links does the header emit."""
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
  nodes{ handle title items{ id title type
    items{ id title type items{ id title type items{ id title type } } } } } } }"""
allmenus = {}
cur = None
while True:
    d = gql(Q, {"c": cur})
    ms = d["menus"]
    for m in ms["nodes"]:
        allmenus[m["handle"]] = m
    if not ms["pageInfo"]["hasNextPage"]:
        break
    cur = ms["pageInfo"]["endCursor"]


def walk(items, depth=1, acc=None):
    acc = acc if acc is not None else []
    for it in items or []:
        acc.append((depth, it["type"], it["title"]))
        walk(it.get("items"), depth + 1, acc)
    return acc


print("%-28s %-6s %-9s %s" % ("menu", "nodes", "maxdepth", "deepest-3"))
grand = 0
for h, m in allmenus.items():
    nodes = walk(m["items"])
    depth = max([d for d, _, _ in nodes], default=0)
    grand += len(nodes)
    top = [t for d, _, t in nodes if d == depth][:3]
    print("%-28s %-6d %-9d %s" % (h, len(nodes), depth, ", ".join(top)))
print("\ntotal menu nodes across all menus:", grand)
json.dump({h: [[d, ty, t] for d, ty, t in walk(m["items"])] for h, m in allmenus.items()},
          io.open(ROOT + r"\reewii-open-data\dist\menus.json", "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
print("saved dist\\menus.json")
