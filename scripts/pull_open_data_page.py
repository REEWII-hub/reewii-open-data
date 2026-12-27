# -*- coding: utf-8 -*-
"""Pull the open-data page body so we can place the 'current release + cite as' block."""
import io, json, os, urllib.request

ENV = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-seo\.env"
DIST = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data\dist"
PAGE = "gid://shopify/Page/173418971430"


def env():
    d = {}
    for line in io.open(ENV, encoding="utf-8-sig"):
        line = line.strip()
        if "=" in line and not line.startswith("#"):
            k, v = line.split("=", 1)
            d[k.strip()] = v.strip().strip('"').strip("'")
    return d


E = env()
SHOP, VER = E["SHOPIFY_SHOP"], E.get("SHOPIFY_API_VERSION", "2026-10")
body = {"client_id": E["SHOPIFY_CLIENT_ID"], "client_secret": E["SHOPIFY_CLIENT_SECRET"], "grant_type": "client_credentials"}
TOK = json.loads(urllib.request.urlopen(urllib.request.Request(
    "https://%s/admin/oauth/access_token" % SHOP, data=json.dumps(body).encode(),
    headers={"Content-Type": "application/json"}), timeout=40).read())["access_token"]


def gql(q, v=None):
    req = urllib.request.Request("https://%s/admin/api/%s/graphql.json" % (SHOP, VER),
                                 data=json.dumps({"query": q, "variables": v or {}}).encode(),
                                 headers={"Content-Type": "application/json", "X-Shopify-Access-Token": TOK})
    return json.loads(urllib.request.urlopen(req, timeout=90).read())


d = gql('query($id: ID!){ page(id:$id){ id title handle body updatedAt } }', {"id": PAGE})["data"]["page"]
print("title:", d["title"], "| handle:", d["handle"], "| chars:", len(d["body"]), "| updated:", d["updatedAt"])
if not os.path.isdir(DIST):
    os.makedirs(DIST)
io.open(os.path.join(DIST, "open_data_before_version_block.html"), "w", encoding="utf-8").write(d["body"])
lines = d["body"].split("\n")
print("--- first 40 lines ---")
for i, ln in enumerate(lines[:40]):
    print(i, ln[:200])
print("--- headings ---")
for i, ln in enumerate(lines):
    if "<h1" in ln or "<h2" in ln:
        print(i, ln[:160])
