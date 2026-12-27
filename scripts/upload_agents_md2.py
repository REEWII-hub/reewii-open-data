# -*- coding: utf-8 -*-
"""Upload the patched agents.md template."""
import io, json, urllib.request, urllib.parse
BASE = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data"
env = dict(l.strip().split("=", 1) for l in
           io.open(r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-seo\.env",
                   encoding="utf-8-sig").read().splitlines() if "=" in l and not l.strip().startswith("#"))
SHOP = env["SHOPIFY_SHOP"].replace(".myshopify.com", "") + ".myshopify.com"
VER = env["SHOPIFY_API_VERSION"]
b = urllib.parse.urlencode({"grant_type": "client_credentials", "client_id": env["SHOPIFY_CLIENT_ID"],
                            "client_secret": env["SHOPIFY_CLIENT_SECRET"]}).encode()
TOK = json.loads(urllib.request.urlopen(urllib.request.Request(
    "https://%s/admin/oauth/access_token" % SHOP, data=b), timeout=30).read())["access_token"]


def gql(q, v=None):
    payload = json.dumps({"query": q, "variables": v or {}}).encode()
    req = urllib.request.Request("https://%s/admin/api/%s/graphql.json" % (SHOP, VER), data=payload,
                                 headers={"X-Shopify-Access-Token": TOK, "Content-Type": "application/json"})
    r = json.loads(urllib.request.urlopen(req, timeout=90).read())
    if "errors" in r:
        raise RuntimeError(json.dumps(r["errors"])[:500])
    return r


content = io.open(BASE + r"\dist\theme_all\templates__agents.md.liquid", encoding="utf-8").read()
MUT = """mutation($themeId:ID!, $files:[OnlineStoreThemeFilesUpsertFileInput!]!){
  themeFilesUpsert(themeId:$themeId, files:$files){ userErrors{ filename message } } }"""
r = gql(MUT, {"themeId": env["SHOPIFY_THEME_ID"], "files": [
    {"filename": "templates/agents.md.liquid", "body": {"type": "TEXT", "value": content}}]})
print("upsert:", r["data"]["themeFilesUpsert"]["userErrors"] or "OK", "| sent", len(content), "chars")

CHK = """query($id:ID!){ theme(id:$id){ files(first:5, filenames:["templates/agents.md.liquid"]){ nodes{
  filename size body{ ... on OnlineStoreThemeFileBodyText{ content } } } } } }"""
n = gql(CHK, {"id": env["SHOPIFY_THEME_ID"]})["data"]["theme"]["files"]["nodes"][0]
print("readback size:", n["size"], "| has cite page:", "cite-reewii-open-data" in n["body"]["content"])

