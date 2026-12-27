# -*- coding: utf-8 -*-
"""Print the full collection-description section so we can see whether it outputs
rich HTML or stripped text, and what the heading does."""
import http.client, io, json, os, ssl

ROOT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat"
env = {}
for l in io.open(ROOT + r"\reewii-seo\.env", encoding="utf-8-sig").read().splitlines():
    if "=" in l:
        k, v = l.split("=", 1); env[k.strip()] = v.strip().strip('"')
SHOP = env["SHOPIFY_SHOP"].replace(".myshopify.com", "") + ".myshopify.com"
API = env["SHOPIFY_API_VERSION"]
THEME = env["SHOPIFY_THEME_ID"].split("/")[-1]
CTX = ssl.create_default_context(); CTX.check_hostname = False; CTX.verify_mode = ssl.CERT_NONE
C = http.client.HTTPSConnection("127.0.0.1", 7890, context=CTX, timeout=90)
C.set_tunnel(SHOP, 443)
b = ("grant_type=client_credentials&client_id=%s&client_secret=%s"
     % (env["SHOPIFY_CLIENT_ID"], env["SHOPIFY_CLIENT_SECRET"])).encode()
C.request("POST", "/admin/oauth/access_token", body=b,
          headers={"Content-Type": "application/x-www-form-urlencoded"})
TOK = json.loads(C.getresponse().read().decode())["access_token"]
C.request("GET", "/admin/api/%s/themes/%s/assets.json?asset[key]=sections/collection-description.liquid"
          % (API, THEME), headers={"X-Shopify-Access-Token": TOK})
r = C.getresponse()
v = json.loads(r.read().decode())["asset"]["value"]
out = os.path.join(ROOT, "reewii-open-data", "dist", "collection-description.liquid.txt")
io.open(out, "w", encoding="utf-8").write(v)
print("saved", out, len(v), "chars")
print(v[:5200])
