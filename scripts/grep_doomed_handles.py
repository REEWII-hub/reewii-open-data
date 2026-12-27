# -*- coding: utf-8 -*-
"""Find theme assets that hard-code the doomed collection handles."""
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
assets = json.loads(C.getresponse().read().decode())["assets"]
keys = [a["key"] for a in assets if a["key"].endswith((".liquid", ".json", ".js", ".css"))]
print("scannable assets:", len(keys))

hits = []
for k in keys:
    C.request("GET", "/admin/api/%s/themes/%s/assets.json?asset[key]=%s" % (API, THEME, k), headers=H)
    r = C.getresponse(); body = r.read()
    if r.status != 200:
        continue
    v = (json.loads(body.decode())["asset"].get("value") or "")
    for d in DOOMED:
        if d in v:
            n = v.count(d)
            lines = [i + 1 for i, ln in enumerate(v.splitlines()) if d in ln]
            hits.append((k, d, n, lines[:5]))
for h in hits:
    print("HIT %-46s %-26s x%-3s lines %s" % h)
print("total hits:", len(hits))
