# -*- coding: utf-8 -*-
"""Pick the next 12 template-body collections by SKU (skipping known-bad pairs) and sample them."""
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


TPL_ALL = """query($c:String){ collections(first:250, after:$c){
  pageInfo{hasNextPage endCursor} nodes{ handle descriptionHtml productsCount{count} } } }"""
import re
rows, cur = [], None
while True:
    d = gql(TPL_ALL, {"c": cur})["data"]["collections"]
    rows += d["nodes"]
    if not d["pageInfo"]["hasNextPage"]:
        break
    cur = d["pageInfo"]["endCursor"]

TPL = re.compile(r"^(shop the|discover|browse|bring home|explore)\b.*reewii", re.I)
BOILER = re.compile(r"(dependable pieces designed for real homes|designed to bring lasting function and quiet style|"
                    r"durable construction and details chosen for daily living|clean-lined and modern pieces built for real homes)", re.I)
SKIP = {"dining-and-kitchen", "bedding-and-textiles-bedding-and-blankets",
        "living-room-chairs-and-seating", "home-office", "other",
        "industrial-and-area-lights", "party-packs-and-favors", "holiday-decorations",
        "bed-sheets-2", "bath-mats-and-rugs", "fire-pits"}

cand = []
for n in rows:
    t = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", n["descriptionHtml"] or "")).strip()
    if t and TPL.match(t) and BOILER.search(t) and n["handle"] not in SKIP:
        cand.append((n["productsCount"]["count"], n["handle"]))
cand.sort(reverse=True)
print("template bodies total:", len([1 for n in rows if (n['descriptionHtml'] or '') and
                                     TPL.match(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", n['descriptionHtml'] or "")).strip() or "")
                                     and BOILER.search(n['descriptionHtml'] or "")]))
print("candidates after skip:", len(cand))
pick = [h for c, h in cand[:12]]
print("next 12:", pick)

Q = """query($h:String!){ collectionByHandle(handle:$h){ id title
  products(first:20){ nodes{ title productType priceRangeV2{minVariantPrice{amount}} } } } }"""
out = {}
for h in pick:
    c = gql(Q, {"h": h})["data"]["collectionByHandle"]
    nodes = c["products"]["nodes"]
    types = collections.Counter((n["productType"] or "(none)").strip() for n in nodes)
    prices = [float(n["priceRangeV2"]["minVariantPrice"]["amount"]) for n in nodes]
    out[h] = {"id": c["id"], "title": c["title"], "types": types.most_common(),
              "min": min(prices), "max": max(prices), "sample": [n["title"] for n in nodes[:7]]}
    print("\n== %-46s $%.0f-%.0f" % (h, out[h]["min"], out[h]["max"]))
    print("   " + ", ".join("%s x%d" % (t, n) for t, n in types.most_common(5)))
    for t in out[h]["sample"][:6]:
        print("     -", t[:74])
io.open(BASE + r"\dist\template_batch10_samples.json", "w", encoding="utf-8").write(
    json.dumps(out, ensure_ascii=False, indent=1))
