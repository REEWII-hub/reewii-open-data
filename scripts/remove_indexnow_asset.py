# -*- coding: utf-8 -*-
"""Remove the IndexNow key asset we uploaded to the theme (it is on cdn.shopify.com,
a different host from reewii.com, so it can never validate)."""
import http.client, io, json, ssl

ROOT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat"
KEY = io.open(ROOT + r"\reewii-open-data\.indexnow_key", encoding="utf-8").read().strip()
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
C.request("DELETE", "/admin/api/%s/themes/%s/assets.json?asset[key]=assets/%s.txt"
          % (API, THEME, KEY), headers={"X-Shopify-Access-Token": TOK})
r = C.getresponse()
print("delete ->", r.status, r.read().decode()[:160])
