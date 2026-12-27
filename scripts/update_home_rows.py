# -*- coding: utf-8 -*-
"""Trim homepage product rows: promotional_collections 2 rows -> 1, then publish."""
import http.client, io, json, ssl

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

C.request("GET", "/admin/api/%s/themes/%s/assets.json?asset[key]=templates/index.json" % (API, THEME), headers=H)
r = C.getresponse()
tpl = json.loads(json.loads(r.read().decode())["asset"]["value"])

s = tpl["sections"]["promotional_collections_yuKzog"]
before = s["settings"].get("desktop_number_of_rows")
s["settings"]["desktop_number_of_rows"] = 1
print("promotional_collections rows:", before, "->", s["settings"]["desktop_number_of_rows"])

payload = json.dumps({"asset": {"key": "templates/index.json",
                                "value": json.dumps(tpl, ensure_ascii=False)}})
C.request("PUT", "/admin/api/%s/themes/%s/assets.json" % (API, THEME), body=payload, headers=H)
rr = C.getresponse(); out = rr.read().decode()
print("PUT", rr.status, out[:160])
