# -*- coding: utf-8 -*-
"""Spot-verify the duplicate-title rewrites and recount remaining duplicate groups from a fresh scan."""
import io, json, time, urllib.request, urllib.parse
from collections import Counter

BASE = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data"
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
        raise RuntimeError(json.dumps(r["errors"])[:200])
    return r


plan = json.load(io.open(BASE + r"\dist\product_dup_title_applied.json", encoding="utf-8"))
Q = """query($ids:[ID!]!){ nodes(ids:$ids){ ... on Product { id title } } }"""
ok = 0
for i in range(0, len(plan), 50):
    chunk = plan[i:i + 50]
    got = {n["id"]: n["title"] for n in gql(Q, {"ids": [c["id"] for c in chunk]})["data"]["nodes"] if n}
    for c in chunk:
        if got.get(c["id"]) == c["new"]:
            ok += 1
    time.sleep(0.2)
print("rewrites verified: %d / %d" % (ok, len(plan)))

Q2 = """query($after:String){ products(first:250, after:$after){ pageInfo{hasNextPage endCursor}
 edges{ node{ title } } } }"""
c = Counter()
after = None
while True:
    d = gql(Q2, {"after": after})["data"]["products"]
    for e in d["edges"]:
        c[e["node"]["title"].strip().lower()] += 1
    if not d["pageInfo"]["hasNextPage"]:
        break
    after = d["pageInfo"]["endCursor"]
dups = {t: n for t, n in c.items() if n > 1}
print("products:", sum(c.values()), "| duplicate title groups:", len(dups),
      "| affected products:", sum(dups.values()))
