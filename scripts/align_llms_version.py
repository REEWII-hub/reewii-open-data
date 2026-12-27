# -*- coding: utf-8 -*-
"""Align /llms.txt wording with the open-data page: catalogue release v2.3.0, data v2.2.0."""
import io, json, os, urllib.request

ENV = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-seo\.env"
DIST = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data\dist"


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


q = 'query($id: ID!){ theme(id:$id){ files(filenames:["templates/agents.md.liquid"]){ nodes{ body{ ... on OnlineStoreThemeFileBodyText { content } } } } } }'
md = gql(q, {"id": E["SHOPIFY_THEME_ID"]})["data"]["theme"]["files"]["nodes"][0]["body"]["content"]

OLD = "today v2.2.0, 24 tables, 275 rows, CC BY 4.0."
NEW = "today the catalogue release v2.3.0, whose data is v2.2.0 — 24 tables, 275 rows, CC BY 4.0."

if NEW in md:
    print("SKIP: already updated")
    raise SystemExit(0)
if OLD not in md:
    raise SystemExit("anchor not found")

md2 = md.replace(OLD, NEW, 1)
print("chars %d -> %d" % (len(md), len(md2)))
io.open(os.path.join(DIST, "agents_after_version_align.liquid"), "w", encoding="utf-8").write(md2)

up = gql("""mutation($themeId: ID!, $files: [OnlineStoreThemeFilesUpsertFileInput!]!) {
  themeFilesUpsert(themeId: $themeId, files: $files) { upsertedThemeFiles { filename } userErrors { field message } } }""",
         {"themeId": E["SHOPIFY_THEME_ID"],
          "files": [{"filename": "templates/agents.md.liquid", "body": {"type": "TEXT", "value": md2}}]})
print("userErrors:", up["data"]["themeFilesUpsert"]["userErrors"])
