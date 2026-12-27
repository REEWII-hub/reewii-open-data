# -*- coding: utf-8 -*-
"""Evidence: are the 48-product style x room collections sharing the same product sets?"""
import io, json, itertools, collections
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


thin = json.loads(io.open(BASE + r"\dist\collections_still_thin.json", encoding="utf-8").read())
style = [t["handle"] for t in thin if t["products"] == 48]
print("thin collections:", len(thin), "| the 48-product style group:", len(style))

Q = """query($h:String!){ collectionByHandle(handle:$h){ title
  products(first:48){ nodes{ id } } } }"""
sets = {}
for h in style + ["kitchen"]:
    d = gql(Q, {"h": h})["data"]["collectionByHandle"]
    if not d:
        continue
    sets[h] = [n["id"] for n in d["products"]["nodes"]]

sig = collections.defaultdict(list)
for h, ids in sets.items():
    sig[tuple(sorted(ids))].append(h)
print("\ndistinct product sets among them:", len(sig))
for k, v in sorted(sig.items(), key=lambda x: -len(x[1])):
    print("  %2d collections share one %d-product set: %s" % (len(v), len(k), ", ".join(v[:8]) + (" ..." if len(v) > 8 else "")))

base = None
for h in style:
    if h in sets:
        base = h; break
if base:
    bs = set(sets[base])
    print("\noverlap with %s:" % base)
    for h in style:
        if h in sets and h != base:
            ov = len(bs & set(sets[h]))
            print("   %-42s %2d/48" % (h, ov))
