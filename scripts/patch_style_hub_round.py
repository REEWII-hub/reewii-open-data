# -*- coding: utf-8 -*-
"""Make the style-hub discount percentage match the PDP rounding (float division, not integer floor)."""
import http.client, io, json, ssl

ROOT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat"
OUT = ROOT + r"\reewii-open-data\dist"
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

K = "sections/page-style-hub.liquid"
C.request("GET", "/admin/api/%s/themes/%s/assets.json?asset[key]=%s" % (API, THEME, K), headers=H)
v = json.loads(C.getresponse().read().decode())["asset"]["value"]

OLD = "times: 100 | divided_by: lpr.compare_at_price | round"
NEW = "times: 100.0 | divided_by: lpr.compare_at_price | round"
n = v.count(OLD)
print("occurrences:", n)
if n == 1:
    v2 = v.replace(OLD, NEW)
    payload = json.dumps({"asset": {"key": K, "value": v2}}).encode()
    C.request("PUT", "/admin/api/%s/themes/%s/assets.json" % (API, THEME), headers=H, body=payload)
    r = C.getresponse(); body = r.read()
    print("PUT", r.status, body[:100])
    io.open(OUT + r"\page-style-hub.liquid.now", "w", encoding="utf-8").write(v2)
else:
    print("skip (already float or unexpected count)")
