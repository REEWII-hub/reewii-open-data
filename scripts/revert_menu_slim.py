# -*- coding: utf-8 -*-
"""Revert the drawer-menu cap: restore the exact previous snippet."""
import io, json, urllib.request, urllib.parse

BASE = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data"
env = dict(l.strip().split("=", 1) for l in
           io.open(r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-seo\.env",
                   encoding="utf-8-sig").read().splitlines() if "=" in l and not l.strip().startswith("#"))
SHOP = env["SHOPIFY_SHOP"].replace(".myshopify.com", "") + ".myshopify.com"
VER = env["SHOPIFY_API_VERSION"]
THEME = env["SHOPIFY_THEME_ID"]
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


before = io.open(BASE + r"\dist\drawer_menu_before_slim.liquid", encoding="utf-8").read()
UP = """mutation($themeId:ID!, $files:[OnlineStoreThemeFilesUpsertFileInput!]!){
  themeFilesUpsert(themeId:$themeId, files:$files){ userErrors{ filename message } } }"""
r = gql(UP, {"themeId": THEME, "files": [{"filename": "snippets/drawer-menu.liquid",
                                          "body": {"type": "TEXT", "value": before}}]})
print("restore:", r["data"]["themeFilesUpsert"]["userErrors"] or "OK")

Q = """query($id:ID!, $f:[String!]){ theme(id:$id){ files(first:3, filenames:$f){ nodes{ size
  body{ ... on OnlineStoreThemeFileBodyText{ content } } } } } }"""
now = gql(Q, {"id": THEME, "f": ["snippets/drawer-menu.liquid"]})["data"]["theme"]["files"]["nodes"][0]["body"]["content"]
print("identical to before:", now == before, "| size", len(now))
