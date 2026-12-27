# -*- coding: utf-8 -*-
"""Confirm which theme is live, and read back the patched layout line."""
import io, json, urllib.request, urllib.parse

BASE = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data"
env = dict(l.strip().split("=", 1) for l in
           io.open(r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-seo\.env",
                   encoding="utf-8-sig").read().splitlines()
           if "=" in l and not l.strip().startswith("#"))
SHOP = env["SHOPIFY_SHOP"].replace(".myshopify.com", "") + ".myshopify.com"
VER = env["SHOPIFY_API_VERSION"]
b = urllib.parse.urlencode({"grant_type": "client_credentials",
                            "client_id": env["SHOPIFY_CLIENT_ID"],
                            "client_secret": env["SHOPIFY_CLIENT_SECRET"]}).encode()
TOK = json.loads(urllib.request.urlopen(
    urllib.request.Request("https://%s/admin/oauth/access_token" % SHOP, data=b), timeout=30).read())["access_token"]


def gql(q, v=None):
    payload = json.dumps({"query": q, "variables": v or {}}).encode()
    req = urllib.request.Request("https://%s/admin/api/%s/graphql.json" % (SHOP, VER), data=payload,
                                 headers={"X-Shopify-Access-Token": TOK, "Content-Type": "application/json"})
    r = json.loads(urllib.request.urlopen(req, timeout=90).read())
    if "errors" in r:
        raise RuntimeError(json.dumps(r["errors"])[:400])
    return r


print(gql("{ themes(first:10){ nodes{ id name role } } }")["data"]["themes"]["nodes"])
FQ = """query($id:ID!){ theme(id:$id){ name role files(first:2, filenames:["layout/theme.liquid"]){ nodes{ filename body{ ... on OnlineStoreThemeFileBodyText { content } } } } } }"""
t = gql(FQ, {"id": env["SHOPIFY_THEME_ID"]})["data"]["theme"]
print("theme:", t["name"], "role:", t["role"])
layout = t["files"]["nodes"][0]["body"]["content"]
for ln in layout.split("\n"):
    if "rw-answer-block" in ln or "rw-collection-hero" in ln:
        print("   >", ln.strip()[:160])
io.open(BASE + r"\dist\theme_layout_after_answer_block.liquid", "w", encoding="utf-8").write(layout)
