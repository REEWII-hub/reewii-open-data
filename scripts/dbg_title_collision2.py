# -*- coding: utf-8 -*-
"""Standalone: which plan entries collide with an existing short title of another collection."""
import io, json, os, sys
import rwsock

BASE = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data"
env = dict(l.strip().split("=", 1) for l in
           io.open(BASE + r"\..\reewii-seo\.env", encoding="utf-8-sig").read().splitlines()
           if "=" in l and not l.strip().startswith("#"))
SHOP = env["SHOPIFY_SHOP"].replace(".myshopify.com", "") + ".myshopify.com"
VER = env["SHOPIFY_API_VERSION"]
TOK = env["SHOPIFY_ADMIN_TOKEN"] if "SHOPIFY_ADMIN_TOKEN" in env else None
if not TOK:
    import urllib.request, urllib.parse
    body = urllib.parse.urlencode({"grant_type": "client_credentials",
                                   "client_id": env["SHOPIFY_CLIENT_ID"],
                                   "client_secret": env["SHOPIFY_CLIENT_SECRET"]}).encode()
    req = urllib.request.Request("https://%s/admin/oauth/access_token" % SHOP, data=body)
    TOK = json.loads(urllib.request.urlopen(req, timeout=30).read())["access_token"]


def gql(q, v=None):
    import urllib.request
    payload = json.dumps({"query": q, "variables": v or {}}).encode()
    req = urllib.request.Request("https://%s/admin/api/%s/graphql.json" % (SHOP, VER), data=payload,
                                 headers={"X-Shopify-Access-Token": TOK,
                                          "Content-Type": "application/json"})
    return json.loads(urllib.request.urlopen(req, timeout=60).read())


Q = """query($c:String){ collections(first:250, after:$c){
  pageInfo{hasNextPage endCursor} nodes{ handle seo{title} } } }"""
rows, cur = [], None
while True:
    d = gql(Q, {"c": cur})["data"]["collections"]
    rows += d["nodes"]
    if not d["pageInfo"]["hasNextPage"]:
        break
    cur = d["pageInfo"]["endCursor"]

byt = {}
for n in rows:
    t = (n["seo"]["title"] or "").strip()
    if t and len(t) <= 60:
        byt.setdefault(t.lower(), []).append(n["handle"])

plan = json.loads(io.open(BASE + r"\dist\title_rewrite_plan.json", encoding="utf-8").read())
hits = [(q["handle"], q["old"], q["new"], byt[q["new"].lower()]) for q in plan if q["new"].lower() in byt]
print("collections:", len(rows), "| plan:", len(plan), "| hits:", len(hits))
for h in hits:
    print("   ", h)
