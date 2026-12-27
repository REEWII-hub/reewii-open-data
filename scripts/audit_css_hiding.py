# -*- coding: utf-8 -*-
"""Check CSS rules that could hide compare-at / free-shipping / badges on collection cards."""
import http.client, io, json, ssl, re

ROOT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat"
env = {}
for l in io.open(ROOT + r"\reewii-seo\.env", encoding="utf-8-sig").read().splitlines():
    if "=" in l:
        k, v = l.split("=", 1); env[k.strip()] = v.strip().strip('"')
SHOP = env["SHOPIFY_SHOP"].replace(".myshopify.com", "") + ".myshopify.com"
API = env["SHOPIFY_API_VERSION"]
THEME = env["SHOPIFY_THEME_ID"].split("/")[-1]
CTX = ssl.create_default_context(); CTX.check_hostname = False; CTX.verify_mode = ssl.CERT_NONE
import rwsock; C = rwsock.connect(SHOP, CTX)
b = ("grant_type=client_credentials&client_id=%s&client_secret=%s"
     % (env["SHOPIFY_CLIENT_ID"], env["SHOPIFY_CLIENT_SECRET"])).encode()
C.request("POST", "/admin/oauth/access_token", body=b,
          headers={"Content-Type": "application/x-www-form-urlencoded"})
tok = json.loads(C.getresponse().read().decode())["access_token"]
H = {"X-Shopify-Access-Token": tok, "Content-Type": "application/json"}

C.request("GET", "/admin/api/%s/themes/%s/assets.json" % (API, THEME), headers=H)
keys = [a["key"] for a in json.loads(C.getresponse().read().decode())["assets"]]
css = [k for k in keys if re.search(r"\.css(\.liquid)?$", k)]
print("css assets:", len(css))
for k in css:
    C.request("GET", "/admin/api/%s/themes/%s/assets.json?asset[key]=%s" % (API, THEME, k), headers=H)
    v = json.loads(C.getresponse().read().decode())["asset"].get("value") or ""
    for m in re.finditer(r"[^{}]{0,120}(compare-at-price|rw-ship|rw-badges)[^{}]{0,120}\{[^}]{0,160}\}", v):
        s = m.group(0).replace("\n", " ")
        if re.search(r"display\s*:\s*none|visibility\s*:\s*hidden", s):
            print("  HIDE?", k, "::", s[:220])
print("done")
