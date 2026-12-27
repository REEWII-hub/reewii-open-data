# -*- coding: utf-8 -*-
"""Inspect the collections whose body copy shares an identical opening (template leftovers)."""
import io, json, re, collections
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
  pageInfo{hasNextPage endCursor} nodes{ handle descriptionHtml } } }"""
rows, cur = [], None
while True:
    d = gql(Q, {"c": cur})["data"]["collections"]
    rows += d["nodes"]
    if not d["pageInfo"]["hasNextPage"]:
        break
    cur = d["pageInfo"]["endCursor"]

def txt(h):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", h or "")).strip()

g = collections.defaultdict(list)
for n in rows:
    t = txt(n["descriptionHtml"])
    if len(t) >= 60:
        g[t[:60].lower()].append((n["handle"], len(t.split()), t))
multi = {k: v for k, v in g.items() if len(v) > 1}
print("groups:", len(multi), "| collections in groups:", sum(len(v) for v in multi.values()))
for k, v in sorted(multi.items(), key=lambda x: -len(x[1]))[:12]:
    print("\n--- %d collections, opening: %r" % (len(v), k))
    for h, w, t in v[:8]:
        print("    %-38s %3dw  %s..." % (h, w, t[len(k):len(k) + 60]))
