# -*- coding: utf-8 -*-
"""Find every theme asset that can emit <meta name="robots">."""
import http.client, io, json, ssl, time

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
r = C.getresponse(); raw = r.read()
assets = json.loads(raw.decode()).get("assets", [])
keys = sorted(a["key"] for a in assets if a["key"].endswith(".liquid"))
print("liquid assets:", len(keys))

hits = []
for k in keys:
    C.request("GET", "/admin/api/%s/themes/%s/assets.json?asset[key]=%s" % (API, THEME, k), headers=H)
    rr = C.getresponse(); body = rr.read()
    if rr.status != 200:
        print("ERR", k, rr.status); continue
    v = json.loads(body.decode())["asset"].get("value", "") or ""
    if "robots" in v:
        for ln, line in enumerate(v.splitlines(), 1):
            if "robots" in line:
                hits.append((k, ln, line.strip()[:150]))
print("assets containing robots:", len(set(h[0] for h in hits)))
for h in hits:
    print("%-55s L%-5s %s" % h)
