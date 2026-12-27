# -*- coding: utf-8 -*-
"""Verify the 238 rewritten titles against live data, entry by entry."""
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


Q = """query($c:String){ collections(first:250, after:$c){
  pageInfo{hasNextPage endCursor} nodes{ handle seo{title} } } }"""
live, cur = {}, None
while True:
    d = gql(Q, {"c": cur})["data"]["collections"]
    for n in d["nodes"]:
        live[n["handle"]] = (n["seo"]["title"] or "").strip()
    if not d["pageInfo"]["hasNextPage"]:
        break
    cur = d["pageInfo"]["endCursor"]

plan = json.loads(io.open(BASE + r"\dist\title_rewrite_plan.json", encoding="utf-8").read())
ok = bad = miss = 0
fails = []
for p in plan:
    t = live.get(p["handle"])
    if t is None:
        miss += 1
    elif t == p["new"]:
        ok += 1
    else:
        bad += 1
        fails.append((p["handle"], p["new"], t))
print("plan:", len(plan), "| exact match:", ok, "| mismatched:", bad, "| handle missing:", miss)
for h, want, got in fails[:15]:
    print("  MISMATCH", h)
    print("     want:", want)
    print("     live:", got)

# site-wide counter: how many titles still > 60, and suffix split
over = [(h, t) for h, t in live.items() if len(t) > 60]
suf = {}
for h, t in live.items():
    if not t:
        suf["(empty)"] = suf.get("(empty)", 0) + 1
        continue
    low = t.lower()
    if low.endswith("| reewii"):
        suf["| ReeWii"] = suf.get("| ReeWii", 0) + 1
    elif low.endswith("- reewii"):
        suf["- ReeWii"] = suf.get("- ReeWii", 0) + 1
    else:
        suf["other"] = suf.get("other", 0) + 1
print("\ncollections:", len(live), "| titles > 60:", len(over), "| suffix mix:", suf)
for h, t in over[:10]:
    print("   ", len(t), h, t)
