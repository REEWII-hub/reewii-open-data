# -*- coding: utf-8 -*-
"""只读：dump 全部 navigation menu 及嵌套 items，并按关键词查 collection。"""
import io, json, os, urllib.request

ENV = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-seo\.env"
OUT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data\dist\menus_dump.json"


def env():
    d = {}
    for line in io.open(ENV, encoding="utf-8-sig"):
        line = line.strip()
        if "=" in line and not line.startswith("#"):
            k, v = line.split("=", 1)
            d[k.strip()] = v.strip().strip('"').strip("'")
    return d


E = env()
SHOP, VER = E["SHOPIFY_SHOP"], E.get("SHOPIFY_API_VERSION", "2026-10")


def tok():
    body = {"client_id": E["SHOPIFY_CLIENT_ID"], "client_secret": E["SHOPIFY_CLIENT_SECRET"],
            "grant_type": "client_credentials"}
    return json.loads(urllib.request.urlopen(urllib.request.Request(
        "https://%s/admin/oauth/access_token" % SHOP, data=json.dumps(body).encode(),
        headers={"Content-Type": "application/json"}), timeout=40).read())["access_token"]


TOK = tok()


def gql(q, v=None):
    req = urllib.request.Request("https://%s/admin/api/%s/graphql.json" % (SHOP, VER),
                                 data=json.dumps({"query": q, "variables": v or {}}).encode(),
                                 headers={"Content-Type": "application/json", "X-Shopify-Access-Token": TOK})
    return json.loads(urllib.request.urlopen(req, timeout=90).read())


ITEM = """
fragment I on MenuItem {
  id title type url resourceId tags
  items { id title type url resourceId }
}
query {
  menus(first: 30) {
    nodes { id handle title isDefault items { ...I } }
  }
}
"""
res = gql(ITEM)
if "errors" in res:
    print(json.dumps(res["errors"], ensure_ascii=False)[:400])
data = res["data"]["menus"]["nodes"]
print("menus:", len(data))
for m in data:
    n = len(m["items"])
    print("  %-22s %-36s items=%d default=%s" % (m["handle"], m["title"], n, m["isDefault"]))

# 找 Open Data 出现在哪
hits = []


def walk(menu, items, depth=1, parent=""):
    for i, it in enumerate(items):
        if "open data" in (it.get("title") or "").lower() or "open-data" in (it.get("url") or "").lower():
            hits.append({"menu": menu, "depth": depth, "index": i, "parent": parent, **it})
            print("\nHIT menu=%s depth=%d parent=%r\n  %s" % (menu, depth, parent, json.dumps(it, ensure_ascii=False)[:400]))
        if it.get("items"):
            walk(menu, it["items"], depth + 1, it.get("title"))


for m in data:
    walk(m["handle"], m["items"])

json.dump({"menus": data, "hits": hits}, io.open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("\nhits:", len(hits), "->", OUT)

# collections 里有没有叫 Open Data 的
q2 = 'query{ collections(first:250){ nodes{ id handle title } } }'
cols = gql(q2)["data"]["collections"]["nodes"]
for c in cols:
    if "open" in c["title"].lower() or "open" in c["handle"].lower():
        print("collection:", c)
print("collections total:", len(cols))
