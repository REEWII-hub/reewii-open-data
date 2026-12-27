# -*- coding: utf-8 -*-
"""Generic: upload a local liquid file to a theme asset key.  usage: put_asset.py <local> <key>"""
import io, json, ssl, http.client, sys
ROOT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat"
env = {}
for l in io.open(ROOT + r"\reewii-seo\.env", encoding="utf-8-sig").read().splitlines():
    if "=" in l:
        k, v = l.split("=", 1); env[k.strip()] = v.strip().strip('"')
SHOP = env["SHOPIFY_SHOP"].replace(".myshopify.com", "") + ".myshopify.com"
API = env["SHOPIFY_API_VERSION"]; THEME = env["SHOPIFY_THEME_ID"].split("/")[-1]
CTX = ssl.create_default_context(); CTX.check_hostname = False; CTX.verify_mode = ssl.CERT_NONE
import rwsock; C = rwsock.connect(SHOP, CTX)
b = ("grant_type=client_credentials&client_id=%s&client_secret=%s"
     % (env["SHOPIFY_CLIENT_ID"], env["SHOPIFY_CLIENT_SECRET"])).encode()
C.request("POST", "/admin/oauth/access_token", body=b,
          headers={"Content-Type": "application/x-www-form-urlencoded"})
tok = json.loads(C.getresponse().read().decode())["access_token"]
H = {"X-Shopify-Access-Token": tok, "Content-Type": "application/json"}

local, key = sys.argv[1], sys.argv[2]
src = io.open(local, encoding="utf-8").read()
C.request("PUT", "/admin/api/%s/themes/%s/assets.json" % (API, THEME),
          body=json.dumps({"asset": {"key": key, "value": src}}).encode(), headers=H)
r = C.getresponse(); print(r.status, r.read().decode()[:200])
