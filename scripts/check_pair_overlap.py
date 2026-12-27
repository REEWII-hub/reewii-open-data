# -*- coding: utf-8 -*-
"""Pairwise overlap for the two farmhouse sets and contemporary-dining vs kitchen."""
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


PAIRS = [("farmhouse-dining-room-furniture", "farmhouse-kitchen-furniture"),
         ("contemporary-dining-room-furniture", "contemporary-kitchen-furniture"),
         ("farmhouse-dining-room-furniture", "farmhouse-home-furniture")]
Q = """query($h:String!){ collectionByHandle(handle:$h){ products(first:48){ nodes{ id title } } } }"""
cache = {}


def get(h):
    if h not in cache:
        cache[h] = gql(Q, {"h": h})["data"]["collectionByHandle"]["products"]["nodes"]
    return cache[h]


for a, b in PAIRS:
    A, B = get(a), get(b)
    ia, ib = {x["id"] for x in A}, {x["id"] for x in B}
    print("%-40s vs %-40s %2d/%d overlap by id" % (a, b, len(ia & ib), len(ia)))
    ta = {x["title"].strip().lower() for x in A}
    tb = {x["title"].strip().lower() for x in B}
    print("   by title: %d/%d" % (len(ta & tb), len(ta)))
