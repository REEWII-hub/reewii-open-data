# -*- coding: utf-8 -*-
"""Dump layout/theme.liquid and show the collection FAQ region."""
import io, json, re, ssl, http.client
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
H = {"X-Shopify-Access-Token": tok}
C.request("GET", "/admin/api/%s/themes/%s/assets.json?asset[key]=layout/theme.liquid" % (API, THEME), headers=H)
r = C.getresponse(); raw = r.read().decode()
val = json.loads(raw)["asset"]["value"]
io.open(ROOT + r"\reewii-open-data\dist\theme.liquid.orig", "w", encoding="utf-8").write(val)
print("theme.liquid bytes:", len(val))
lines = val.splitlines()
for i, line in enumerate(lines, 1):
    if re.search(r"faq|rw-|content_for_layout|sections '|section '", line, re.I):
        print("%4d | %s" % (i, line[:170]))
