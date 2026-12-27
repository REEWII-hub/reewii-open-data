# -*- coding: utf-8 -*-
"""Inspect bath-pillows smart-collection rules + product types of the 10 stray items."""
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
        print("ERR", json.dumps(r["errors"])[:300])
    return r


q1 = """{ collectionByHandle(handle:"bath-pillows"){ id title
  ... on Collection { ruleSet { appliedDisjunctively rules { column relation condition } } } } }"""
r = gql(q1)
print(json.dumps(r.get("data"), ensure_ascii=False)[:900])

if not r.get("data") or not r["data"].get("collectionByHandle"):
    q1b = """{ collectionByHandle(handle:"bath-pillows"){ id title
      rules { column relation condition } } }"""
    print("fallback:", json.dumps(gql(q1b).get("data"), ensure_ascii=False)[:900])

HANDLES = ["kids-sensory-swivel-chair-for", "massage-salon-tattoo-chair-wit", "salon-styling-chair-for-hair-s",
           "salon-mat-for-hair-stylist-4-x", "large-double-door-security-saf", "3-51-cubic-ft-fireproof-safe-v",
           "0-23-cu-ft-top-opening-biometr", "large-double-door-coin-operate", "0-27-cu-ft-dual-key-depo",
           "hydraulic-salon-chair-360-swiv"]
q2 = """query($q:String!){ products(first:20, query:$q){ edges{ node{ id handle title productType tags
  collections(first:5){ edges{ node{ handle } } } } } } }"""
print("\n--- types / tags / collections of stray items ---")
for h in HANDLES:
    d = gql(q2, {"q": "handle:" + h})["data"]["products"]["edges"]
    for e in d:
        n = e["node"]
        print("%-32s type=%-22s tags=%s cols=%s" % (
            n["handle"][:32], (n["productType"] or "-")[:22],
            ",".join(n["tags"][:4])[:40],
            ",".join(c["node"]["handle"] for c in n["collections"]["edges"])[:70]))
