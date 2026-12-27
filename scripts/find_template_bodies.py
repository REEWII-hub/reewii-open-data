# -*- coding: utf-8 -*-
"""Detect template-generated collection bodies and rank them by product count."""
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
  nodes{ id handle title descriptionHtml productsCount{count} } } }"""
rows, cur = [], None
while True:
    d = gql(Q, {"c": cur})["data"]["collections"]
    rows += d["nodes"]
    if not d["pageInfo"]["hasNextPage"]:
        break
    cur = d["pageInfo"]["endCursor"]

TPL = re.compile(r"^(shop the|discover|browse|bring home|explore)\b.*reewii", re.I)
BOILER = re.compile(r"(dependable pieces designed for real homes|designed to bring lasting function and quiet style|"
                    r"durable construction and details chosen for daily living|clean-lined and modern pieces built for real homes)", re.I)

tpl = []
for n in rows:
    t = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", n["descriptionHtml"] or "")).strip()
    if not t:
        continue
    if TPL.match(t) and BOILER.search(t):
        tpl.append({"id": n["id"], "handle": n["handle"], "title": n["title"],
                    "products": n["productsCount"]["count"], "words": len(t.split()), "body": t})

tpl.sort(key=lambda x: -x["products"])
print("template bodies:", len(tpl), "| covering products:", sum(t["products"] for t in tpl))
print("\ntop 25 by product count:")
for t in tpl[:25]:
    print("  %-44s %5d products  %3dw" % (t["handle"], t["products"], t["words"]))
io.open(BASE + r"\dist\template_bodies.json", "w", encoding="utf-8").write(
    json.dumps(tpl, ensure_ascii=False, indent=1))
