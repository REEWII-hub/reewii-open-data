# -*- coding: utf-8 -*-
"""Inspect variant options inside big duplicate-title groups to see what can differentiate them."""
import io, json, time, urllib.request, urllib.parse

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
    r = json.loads(urllib.request.urlopen(req, timeout=60).read())
    if "errors" in r:
        raise RuntimeError(json.dumps(r["errors"])[:300])
    return r


aud = json.load(io.open(BASE + r"\dist\product_title_audit.json", encoding="utf-8"))
groups = aud["dup_groups"][:8]

SEARCH = """query($q:String!){ products(first:40, query:$q){ edges{ node{ id handle title
 variants(first:3){ edges{ node{ title selectedOptions{ name value } } } } } } } }"""

for title, cnt in groups:
    print("\n=== [%d] %s" % (cnt, title[:70]))
    d = gql(SEARCH, {"q": 'title:"%s"' % title[:60].replace('"', "")})["data"]["products"]["edges"]
    shown = 0
    for e in d:
        n = e["node"]
        if n["title"].strip().lower() != title.strip().lower():
            continue
        opts = "; ".join("%s=%s" % (o["name"], o["value"]) for o in
                         [x["node"]["selectedOptions"][i] for x in n["variants"]["edges"]
                          for i in range(len(x["node"]["selectedOptions"]))][:4])
        print("   %-46s %s" % (n["handle"][:46], opts[:80]))
        shown += 1
        if shown >= 6:
            break
    time.sleep(0.3)
