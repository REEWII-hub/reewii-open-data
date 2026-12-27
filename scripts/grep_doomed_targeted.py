# -*- coding: utf-8 -*-
"""Targeted scan: only templates/*.json, config/settings_data.json and sections/page-*.liquid."""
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

DOOMED = ["glam-storage-cabinets", "glam-bookcases", "traditional-chair"]
C.request("GET", "/admin/api/%s/themes/%s/assets.json" % (API, THEME), headers=H)
keys = [a["key"] for a in json.loads(C.getresponse().read().decode())["assets"]]
targets = [k for k in keys
           if k.startswith("templates/") and k.endswith(".json")
           or k == "config/settings_data.json"
           or (k.startswith("sections/page-") and k.endswith(".liquid"))]
print("scanning", len(targets), "assets")

hits = []
for k in targets:
    C.request("GET", "/admin/api/%s/themes/%s/assets.json?asset[key]=%s" % (API, THEME, k), headers=H)
    r = C.getresponse(); body = r.read()
    if r.status != 200:
        continue
    v = (json.loads(body.decode())["asset"].get("value") or "")
    for d in DOOMED:
        if d in v:
            hits.append((k, d, v.count(d)))
for h in hits:
    print("HIT %-48s %-26s x%s" % h)
print("total:", len(hits))
