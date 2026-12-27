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
asset_key, local = sys.argv[1], sys.argv[2]
val = io.open(local, encoding="utf-8").read()
payload = json.dumps({"asset": {"key": asset_key, "value": val}}).encode()
u = "https://%s/admin/api/%s/themes/%s/assets.json" % (SHOP, VER, key)
req = urllib.request.Request(u, data=payload, method="PUT",
                             headers={"X-Shopify-Access-Token": TOK, "Content-Type": "application/json"})
r = json.loads(urllib.request.urlopen(req, timeout=120).read())
print("PUT", r["asset"]["key"], "updated_at", r["asset"].get("updated_at"), "len", len(val))
