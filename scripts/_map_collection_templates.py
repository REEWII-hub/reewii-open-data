# -*- coding: utf-8 -*-
"""Map collection template suffixes -> has banner section, plus how many collections use each suffix."""
import io, json, os, re, sys, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import ENV, token, gql

TH = ENV["SHOPIFY_THEME_ID"]
TOK = token(ENV["SHOPIFY_THEME_CLIENT_ID"], ENV["SHOPIFY_THEME_CLIENT_SECRET"])
URL = "https://%s/admin/api/%s/graphql.json" % (ENV["SHOPIFY_SHOP"], ENV["SHOPIFY_API_VERSION"])
HDR = {"X-Shopify-Access-Token": TOK, "Content-Type": "application/json"}


def theme_gql(q, v):
    p = json.dumps({"query": q, "variables": v}).encode()
    r = json.loads(urllib.request.urlopen(urllib.request.Request(URL, data=p, headers=HDR), timeout=120).read())
    if "errors" in r:
        raise RuntimeError(str(r["errors"])[:400])
    return r["data"]


LISTQ = """
query($after: String) { theme(id: "%s") { files(first: 250, after: $after) { nodes { filename } pageInfo { hasNextPage endCursor } } } }
""" % TH
names, after = [], None
while True:
    d = theme_gql(LISTQ, {"after": after})["theme"]["files"]
    names += [n["filename"] for n in d["nodes"]]
    if not d["pageInfo"]["hasNextPage"]:
        break
    after = d["pageInfo"]["endCursor"]

BATCH = """
query($filenames: [String!]!) { theme(id: "%s") { files(filenames: $filenames) { nodes { filename body { ... on OnlineStoreThemeFileBodyText { content } } } } } }
""" % TH

tpl = [n for n in names if n.startswith("templates/collection") and n.endswith(".json")]
print("collection templates:", len(tpl), tpl[:5])
info = {}
for i in range(0, len(tpl), 30):
    d = theme_gql(BATCH, {"filenames": tpl[i:i + 30]})["theme"]["files"]["nodes"]
    for f in d:
        body = (f.get("body") or {}).get("content") or ""
        suffix = f["filename"].split(".")[1] if f["filename"].count(".") >= 2 else "(default)"
        info[suffix] = {
            "banner": '"main-collection-banner"' in body,
            "chero": "rw-collection-hero" in body,
            "bytes": len(body),
        }

CQ = """
query($after: String) { collections(first: 250, after: $after) { nodes { handle templateSuffix } pageInfo { hasNextPage endCursor } } }
"""
counts, cur = {}, None
while True:
    d = gql(CQ, {"after": cur})["collections"]
    for n in d["nodes"]:
        s = n["templateSuffix"] or "(default)"
        counts[s] = counts.get(s, 0) + 1
    if not d["pageInfo"]["hasNextPage"]:
        break
    cur = d["pageInfo"]["endCursor"]

print("\n%-24s %-8s %-6s %-6s %s" % ("suffix", "banner", "chero", "used", "risk"))
for s in sorted(set(list(info) + list(counts))):
    i = info.get(s, {})
    used = counts.get(s, 0)
    hero = s in ("(default)", "small-collection")
    banner = i.get("banner", False)
    risk = ""
    if not hero and not banner and used:
        risk = "NO-H1"
    if hero and banner:
        risk = "ok(banner->h2)"
    print("%-24s %-8s %-6s %-6d %s" % (s, str(banner), str(i.get("chero", False)), used, risk))
