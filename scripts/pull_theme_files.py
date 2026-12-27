# -*- coding: utf-8 -*-
"""Pull the three theme files we are about to touch, into dist\\ for inspection."""
import io, json, os, urllib.request

ENV = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-seo\.env"
DIST = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data\dist"
cfg = {}
for line in io.open(ENV, encoding="utf-8-sig").read().splitlines():
    if "=" in line:
        k, v = line.split("=", 1)
        cfg[k.strip()] = v.strip()
SHOP, VER = cfg["SHOPIFY_SHOP"], cfg["SHOPIFY_API_VERSION"]
THEME = cfg["SHOPIFY_THEME_ID"]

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


FILES = ["templates/agents.md.liquid", "layout/theme.liquid", "snippets/rw-answer-block.liquid"]
q = """query($id:ID!,$f:[String!]!){ theme(id:$id){ files(filenames:$f){ nodes{ filename
  body{ ... on OnlineStoreThemeFileBodyText { content } } } } } }"""
res = gql(q, {"id": THEME, "f": FILES})
if "errors" in res:
    print("ERR", res["errors"])
for n in res["data"]["theme"]["files"]["nodes"]:
    fn = n["filename"]
    body = n["body"]["content"]
    out = os.path.join(DIST, "live_" + fn.replace("/", "__"))
    io.open(out, "w", encoding="utf-8").write(body)
    print("%-40s %7d chars -> %s" % (fn, len(body), out))
