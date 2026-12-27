# -*- coding: utf-8 -*-
"""Find the real handles for the farmhouse / contemporary / mcm pairs."""
import io, json, urllib.request, urllib.parse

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
    r = json.loads(urllib.request.urlopen(req, timeout=60).read())
    if "errors" in r:
        raise RuntimeError(json.dumps(r["errors"])[:400])
    return r


Q = """query($q:String!){ collections(first:30, query:$q){ nodes{ handle title productsCount{count}
 descriptionHtml } } }"""
for kw in ["farmhouse", "contemporary", "mcm", "mid-century"]:
    r = gql(Q, {"q": "title:*%s*" % kw})["data"]["collections"]["nodes"]
    print("== %s (%d)" % (kw, len(r)))
    for c in r:
        print("   %-40s %-34s n=%-5d desc=%d" % (c["handle"], c["title"][:34],
                                                  c["productsCount"]["count"], len(c["descriptionHtml"] or "")))
