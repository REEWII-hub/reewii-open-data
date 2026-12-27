# -*- coding: utf-8 -*-
"""列出全部页面 handle/title，用于内链映射。"""
import io, json, urllib.parse, urllib.request

env = {}
for l in io.open(r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-seo\.env", encoding="utf-8-sig").read().splitlines():
    l = l.strip().lstrip("\ufeff")
    if "=" in l and not l.startswith("#"):
        k, v = l.split("=", 1)
        env[k.strip().strip('"').strip("'")] = v.strip().strip('"').strip("'")
SHOP, VER = env["SHOPIFY_SHOP"], env["SHOPIFY_API_VERSION"]
b = urllib.parse.urlencode({"grant_type": "client_credentials", "client_id": env["SHOPIFY_CLIENT_ID"],
                            "client_secret": env["SHOPIFY_CLIENT_SECRET"]}).encode()
TOK = json.loads(urllib.request.urlopen(urllib.request.Request(
    "https://%s/admin/oauth/access_token" % SHOP, data=b), timeout=40).read())["access_token"]
p = json.dumps({"query": '{ pages(first: 250) { nodes { handle title } } }'}).encode()
r = json.loads(urllib.request.urlopen(urllib.request.Request(
    "https://%s/admin/api/%s/graphql.json" % (SHOP, VER), data=p,
    headers={"X-Shopify-Access-Token": TOK, "Content-Type": "application/json"}), timeout=120).read())
ns = r["data"]["pages"]["nodes"]
print("pages:", len(ns))
for x in sorted(ns, key=lambda y: y["handle"]):
    print("  /pages/%s  <- %s" % (x["handle"], x["title"]))
