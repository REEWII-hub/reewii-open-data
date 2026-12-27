# -*- coding: utf-8 -*-
"""Inspect rw-dataset-schema: does each Dataset carry identifier/DOI/sameAs/isPartOf?"""
import io, json, urllib.request

ENV = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-seo\.env"
cfg = {}
for line in io.open(ENV, encoding="utf-8-sig").read().splitlines():
    if "=" in line:
        k, v = line.split("=", 1)
        cfg[k.strip()] = v.strip()
SHOP, VER, THEME = cfg["SHOPIFY_SHOP"], cfg["SHOPIFY_API_VERSION"], cfg["SHOPIFY_THEME_ID"]
tok = json.load(urllib.request.urlopen(urllib.request.Request(
    "https://%s/admin/oauth/access_token" % SHOP,
    data=json.dumps({"client_id": cfg["SHOPIFY_CLIENT_ID"],
                     "client_secret": cfg["SHOPIFY_CLIENT_SECRET"],
                     "grant_type": "client_credentials"}).encode(),
    headers={"Content-Type": "application/json"}), timeout=60))["access_token"]
URL = "https://%s/admin/api/%s/graphql.json" % (SHOP, VER)


def gql(q, v=None):
    req = urllib.request.Request(URL, data=json.dumps({"query": q, "variables": v or {}}).encode(),
                                 headers={"Content-Type": "application/json",
                                          "X-Shopify-Access-Token": tok})
    return json.load(urllib.request.urlopen(req, timeout=90))


r = gql("""query($id:ID!,$f:[String!]!){theme(id:$id){files(filenames:$f){nodes{filename
 body{... on OnlineStoreThemeFileBodyText{content}}}}}}""",
        {"id": THEME, "f": ["snippets/rw-dataset-schema.liquid"]})
b = r["data"]["theme"]["files"]["nodes"][0]["body"]["content"]
io.open(r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data\dist\live_snippets__rw-dataset-schema.liquid",
        "w", encoding="utf-8").write(b)
print("chars:", len(b))
for kw in ["identifier", "sameAs", "isPartOf", "10.5281", "citation", "license", "version", "dateModified"]:
    print("  %-12s %s" % (kw, kw in b))
print("-" * 60)
print(b[:1200])
