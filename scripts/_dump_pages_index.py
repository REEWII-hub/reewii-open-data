# -*- coding: utf-8 -*-
"""dump 所有 page 的 handle/title/templateSuffix，并标出已挂 rw_style_faq 的模板用到的页面。"""
import io, json, urllib.request

ENV = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-seo\.env"
OUT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data\dist\pages_index.json"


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
body = {"client_id": E["SHOPIFY_CLIENT_ID"], "client_secret": E["SHOPIFY_CLIENT_SECRET"],
        "grant_type": "client_credentials"}
TOK = json.loads(urllib.request.urlopen(urllib.request.Request(
    "https://%s/admin/oauth/access_token" % SHOP, data=json.dumps(body).encode(),
    headers={"Content-Type": "application/json"}), timeout=40).read())["access_token"]


def gql(q, v=None):
    req = urllib.request.Request("https://%s/admin/api/%s/graphql.json" % (SHOP, VER),
                                 data=json.dumps({"query": q, "variables": v or {}}).encode(),
                                 headers={"Content-Type": "application/json", "X-Shopify-Access-Token": TOK})
    out = json.loads(urllib.request.urlopen(req, timeout=120).read())
    if "errors" in out:
        raise SystemExit("GraphQL error: " + json.dumps(out["errors"], ensure_ascii=False)[:400])
    return out["data"]


Q = """query($after:String){
  pages(first:60, after:$after){
    pageInfo{ hasNextPage endCursor }
    nodes{ handle title templateSuffix isPublished updatedAt }
  }
}"""
nodes, after = [], None
while True:
    d = gql(Q, {"after": after})["pages"]
    nodes += d["nodes"]
    if not d["pageInfo"]["hasNextPage"]:
        break
    after = d["pageInfo"]["endCursor"]

json.dump(nodes, io.open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("pages:", len(nodes), "->", OUT)

TPL = ("inspiration", "shop-by-style", "tour", "customer-room-tours")
for n in nodes:
    t = (n.get("templateSuffix") or "") or "(default)"
    if any(k in t for k in TPL) or any(k in n["handle"] for k in TPL):
        print("  %-38s %-14s %s" % (n["handle"], t, n["title"]))
