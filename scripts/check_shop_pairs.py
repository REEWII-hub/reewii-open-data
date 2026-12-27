# -*- coding: utf-8 -*-
"""Overlap for the six shop-* / main collection pairs, to judge 301 vs hub."""
import io, json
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


PAIRS = [("bedroom", "shop-bedroom"), ("living-room", "shop-living-room"),
         ("office", "home-office"), ("dining-kitchen", "dining-and-kitchen"),
         ("lighting", "shop-lighting"), ("storage", "shop-storage"),
         ("mid-century-modern-dining-room-furniture", "mid-century-modern-kitchen-furniture")]
Q = """query($h:String!){ collectionByHandle(handle:$h){ title productsCount{count}
  products(first:250){ nodes{ id } } } }"""
cache = {}


def get(h):
    if h not in cache:
        d = gql(Q, {"h": h})["data"]["collectionByHandle"]
        cache[h] = (d["productsCount"]["count"], {n["id"] for n in d["products"]["nodes"]})
    return cache[h]


for a, b in PAIRS:
    ca, sa = get(a)
    cb, sb = get(b)
    print("%-42s %5d  vs  %-40s %5d   first-250 overlap %3d" % (a, ca, b, cb, len(sa & sb)))
