# -*- coding: utf-8 -*-
"""List duplicate seo-title groups with ids, collection titles and handles."""
import io, json, collections
import rwsock

BASE = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data"
env = dict(l.strip().split("=", 1) for l in
           io.open(BASE + r"\..\reewii-seo\.env", encoding="utf-8-sig").read().splitlines()
           if "=" in l and not l.strip().startswith("#"))
SHOP = env["SHOPIFY_SHOP"].replace(".myshopify.com", "") + ".myshopify.com"
VER = env["SHOPIFY_API_VERSION"]

import urllib.request, urllib.parse
body = urllib.parse.urlencode({"grant_type": "client_credentials",
                               "client_id": env["SHOPIFY_CLIENT_ID"],
                               "client_secret": env["SHOPIFY_CLIENT_SECRET"]}).encode()
req = urllib.request.Request("https://%s/admin/oauth/access_token" % SHOP, data=body)
TOK = json.loads(urllib.request.urlopen(req, timeout=30).read())["access_token"]


def gql(q, v=None):
    payload = json.dumps({"query": q, "variables": v or {}}).encode()
    req = urllib.request.Request("https://%s/admin/api/%s/graphql.json" % (SHOP, VER), data=payload,
                                 headers={"X-Shopify-Access-Token": TOK,
                                          "Content-Type": "application/json"})
    return json.loads(urllib.request.urlopen(req, timeout=60).read())


Q = """query($c:String){ collections(first:250, after:$c){
  pageInfo{hasNextPage endCursor}
  nodes{ id handle title seo{title} productsCount{count} } } }"""
rows, cur = [], None
while True:
    d = gql(Q, {"c": cur})["data"]["collections"]
    rows += d["nodes"]
    if not d["pageInfo"]["hasNextPage"]:
        break
    cur = d["pageInfo"]["endCursor"]

g = collections.defaultdict(list)
for n in rows:
    t = (n["seo"]["title"] or "").strip().lower()
    if t:
        g[t].append(n)
out = []
for k, v in g.items():
    if len(v) > 1:
        out.append({"title": k, "members": [{"id": m["id"], "handle": m["handle"],
                                             "ctitle": m["title"], "products": m["productsCount"]["count"]}
                                            for m in v]})
print("groups:", len(out))
for o in out:
    print("\n==", o["title"])
    for m in o["members"]:
        print("   %-40s %-42s %5d products" % (m["handle"], m["ctitle"][:42], m["products"]))
io.open(BASE + r"\dist\dup_titles.json", "w", encoding="utf-8").write(
    json.dumps(out, ensure_ascii=False, indent=1))
