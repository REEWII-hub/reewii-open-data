# -*- coding: utf-8 -*-
import io, json, sys, urllib.parse, urllib.request
env = {}
for l in io.open(r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-seo\.env", encoding="utf-8-sig").read().splitlines():
    l = l.strip().lstrip("\ufeff")
    if "=" in l and not l.startswith("#"):
        k, v = l.split("=", 1)
        env[k.strip().strip('"').strip("'")] = v.strip().strip('"').strip("'")
SHOP, VER, TID = env["SHOPIFY_SHOP"], env["SHOPIFY_API_VERSION"], env["SHOPIFY_THEME_ID"]
b = urllib.parse.urlencode({"grant_type": "client_credentials", "client_id": env["SHOPIFY_CLIENT_ID"],
                            "client_secret": env["SHOPIFY_CLIENT_SECRET"]}).encode()
TOK = json.loads(urllib.request.urlopen(urllib.request.Request(
    "https://%s/admin/oauth/access_token" % SHOP, data=b), timeout=40).read())["access_token"]
key = TID.split("/")[-1]
for a in sys.argv[1:]:
    u = "https://%s/admin/api/%s/themes/%s/assets.json?asset%%5Bkey%%5D=%s" % (SHOP, VER, key, urllib.parse.quote(a))
    r = json.loads(urllib.request.urlopen(urllib.request.Request(
        u, headers={"X-Shopify-Access-Token": TOK}), timeout=90).read())
    a2 = r["asset"]
    print("=====", a2["key"], a2.get("updated_at"))
    print(a2.get("value", "")[:4000])
