# -*- coding: utf-8 -*-
"""Verify the bath-pillow tag fix."""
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
    return json.loads(urllib.request.urlopen(req, timeout=60).read())


TAG = "bath_textile_bathpillow"
Q = """query($after:String){ products(first:100, after:$after, query:"tag:%s"){
 pageInfo{hasNextPage endCursor} edges{ node{ handle title } } } }""" % TAG
items, after = [], None
while True:
    d = gql(Q, {"after": after})["data"]["products"]
    items += [e["node"] for e in d["edges"]]
    if not d["pageInfo"]["hasNextPage"]:
        break
    after = d["pageInfo"]["endCursor"]
uniq = {p["handle"]: p for p in items}
print("unique products with tag now:", len(uniq))
BAD = ["kids-sensory-swivel-chair", "large-double-door-security-safe", "3-51-cubic-ft-fireproof",
       "0-23-cu-ft-top-opening", "large-double-door-coin-o", "0-27-cu-ft-dual-key-depo",
       "salon-styling-chair", "salon-mat-for-hair-stylist", "massage-salon-tattoo-chair",
       "hydraulic-salon-chair"]
still = [h for h in uniq if any(h.startswith(b) for b in BAD)]
print("stray still tagged:", still or "none")

C = """{ collectionByHandle(handle:"bath-pillows"){ title productsCount{count} } }"""
print(gql(C)["data"]["collectionByHandle"])
