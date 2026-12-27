# -*- coding: utf-8 -*-
"""Peek at collection.room-hub.json settings to see which room it serves."""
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

k = "templates/collection.room-hub.json"
C.request("GET", "/admin/api/%s/themes/%s/assets.json?asset[key]=%s" % (API, THEME, k), headers=H)
v = json.loads(C.getresponse().read().decode())["asset"]["value"]
j = json.loads(v)
print("sections:")
for sid, s in (j.get("sections") or {}).items():
    st = s.get("settings") or {}
    interesting = {kk: vv for kk, vv in st.items() if isinstance(vv, str) and (
        "room" in vv.lower() or "living" in vv.lower() or "bedroom" in vv.lower() or "dining" in vv.lower())}
    print(" ", sid, s.get("type"), interesting if interesting else "")
