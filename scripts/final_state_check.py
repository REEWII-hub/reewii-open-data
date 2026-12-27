# -*- coding: utf-8 -*-
"""Final state check: titles, thin count, and duplicate body copy."""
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
  pageInfo{hasNextPage endCursor} nodes{ handle seo{title} descriptionHtml } } }"""
rows, cur = [], None
while True:
    d = gql(Q, {"c": cur})["data"]["collections"]
    rows += d["nodes"]
    if not d["pageInfo"]["hasNextPage"]:
        break
    cur = d["pageInfo"]["endCursor"]

def txt(h):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", h or "")).strip()

bodies = {n["handle"]: txt(n["descriptionHtml"]) for n in rows}
thin = [h for h, t in bodies.items() if len(t) < 60]
long_t = [n["handle"] for n in rows if len((n["seo"]["title"] or "")) > 60]
dup_t = [k for k, v in collections.Counter((n["seo"]["title"] or "").lower() for n in rows).items()
         if v > 1 and k]
first = collections.Counter(b[:60].lower() for b in bodies.values() if len(b) >= 60)
dup_b = [k for k, v in first.items() if v > 1]

print("collections:", len(rows))
print("titles > 60:", len(long_t), "| duplicate titles:", len(dup_t))
print("with body >= 60 chars:", len(rows) - len(thin), "| thin:", len(thin))
print("bodies sharing the same first 60 chars:", len(dup_b))
print("avg body words:", round(sum(len(t.split()) for t in bodies.values() if len(t) >= 60) /
                               max(1, len([t for t in bodies.values() if len(t) >= 60])), 1))
