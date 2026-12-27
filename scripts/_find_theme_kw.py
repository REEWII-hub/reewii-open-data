# -*- coding: utf-8 -*-
"""List theme files, then fetch all .liquid sections/snippets and locate a keyword."""
import io, json, os, sys, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import ENV, token

TH = ENV["SHOPIFY_THEME_ID"]
TOK = token(ENV["SHOPIFY_THEME_CLIENT_ID"], ENV["SHOPIFY_THEME_CLIENT_SECRET"])
URL = "https://%s/admin/api/%s/graphql.json" % (ENV["SHOPIFY_SHOP"], ENV["SHOPIFY_API_VERSION"])
HDR = {"X-Shopify-Access-Token": TOK, "Content-Type": "application/json"}


def gql(q, v):
    p = json.dumps({"query": q, "variables": v}).encode()
    r = json.loads(urllib.request.urlopen(urllib.request.Request(URL, data=p, headers=HDR), timeout=120).read())
    if "errors" in r:
        raise RuntimeError(str(r["errors"])[:400])
    return r["data"]


LISTQ = """
query($after: String) { theme(id: "%s") { files(first: 250, after: $after) { nodes { filename size } pageInfo { hasNextPage endCursor } } } }
""" % TH

names, after = [], None
while True:
    d = gql(LISTQ, {"after": after})["theme"]["files"]
    names += [n["filename"] for n in d["nodes"]]
    if not d["pageInfo"]["hasNextPage"]:
        break
    after = d["pageInfo"]["endCursor"]
print("theme files:", len(names))

BATCH = """
query($filenames: [String!]!) { theme(id: "%s") { files(filenames: $filenames) { nodes { filename body { ... on OnlineStoreThemeFileBodyText { content } } } } } }
""" % TH

kw = sys.argv[1]
targets = [n for n in names if n.endswith(".liquid") or n.endswith(".json")]
print("liquid targets:", len(targets))
hits = {}
for i in range(0, len(targets), 40):
    chunk = targets[i:i + 40]
    d = gql(BATCH, {"filenames": chunk})["theme"]["files"]["nodes"]
    for f in d:
        body = (f.get("body") or {}).get("content") or ""
        if kw in body:
            idx = body.find(kw)
            hits[f["filename"]] = body[max(0, idx - 200):idx + 160].replace("\n", " ")
for name, ctx in hits.items():
    print("HIT", name)
    print("   ", ctx[:340])
print("total hits:", len(hits))
