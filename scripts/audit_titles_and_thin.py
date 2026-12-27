# -*- coding: utf-8 -*-
"""Post-change audit: duplicate titles site-wide + current thin-body collection count."""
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
  pageInfo{hasNextPage endCursor}
  nodes{ handle title seo{title description} descriptionHtml productsCount{count} } } }"""
rows, cur = [], None
while True:
    d = gql(Q, {"c": cur})["data"]["collections"]
    rows += d["nodes"]
    if not d["pageInfo"]["hasNextPage"]:
        break
    cur = d["pageInfo"]["endCursor"]

titles = collections.Counter((n["seo"]["title"] or "").strip().lower() for n in rows)
dups = {k: v for k, v in titles.items() if v > 1}
print("collections:", len(rows))
print("titles > 60:", sum(1 for n in rows if len((n["seo"]["title"] or "")) > 60))
print("duplicate titles:", len(dups), "covering", sum(dups.values()), "collections")
for k, v in list(dups.items())[:10]:
    print("   %dx %s" % (v, k))

thin = []
for n in rows:
    txt = re.sub(r"<[^>]+>", " ", n["descriptionHtml"] or "")
    txt = re.sub(r"\s+", " ", txt).strip()
    if len(txt) < 60:
        thin.append((n["handle"], n["productsCount"]["count"], len(txt)))
print("\nthin body (<60 chars):", len(thin), "| with products:", sum(1 for x in thin if x[1] > 0))
io.open(BASE + r"\dist\collections_still_thin.json", "w", encoding="utf-8").write(
    json.dumps([{"handle": h, "products": c, "chars": l} for h, c, l in thin],
               ensure_ascii=False, indent=1))
for x in sorted(thin, key=lambda y: -y[1])[:25]:
    print("   %-46s %5d products  %3d chars" % x)
