# -*- coding: utf-8 -*-
"""Add the collection-description section to the remaining collection templates
whose assigned collections currently cannot render their body copy."""
import http.client, io, json, ssl, sys

ROOT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat"
env = {}
for l in io.open(ROOT + r"\reewii-seo\.env", encoding="utf-8-sig").read().splitlines():
    if "=" in l:
        k, v = l.split("=", 1); env[k.strip()] = v.strip().strip('"')
SHOP = env["SHOPIFY_SHOP"].replace(".myshopify.com", "") + ".myshopify.com"
API = env["SHOPIFY_API_VERSION"]
THEME = env["SHOPIFY_THEME_ID"].split("/")[-1]
CTX = ssl.create_default_context(); CTX.check_hostname = False; CTX.verify_mode = ssl.CERT_NONE
APPLY = "--apply" in sys.argv

import rwsock; C = rwsock.connect(SHOP, CTX)
b = ("grant_type=client_credentials&client_id=%s&client_secret=%s"
     % (env["SHOPIFY_CLIENT_ID"], env["SHOPIFY_CLIENT_SECRET"])).encode()
C.request("POST", "/admin/oauth/access_token", body=b,
          headers={"Content-Type": "application/x-www-form-urlencoded"})
tok = json.loads(C.getresponse().read().decode())["access_token"]
H = {"X-Shopify-Access-Token": tok, "Content-Type": "application/json"}


def get_asset(key):
    C.request("GET", "/admin/api/%s/themes/%s/assets.json?asset[key]=%s" % (API, THEME, key), headers=H)
    return json.loads(C.getresponse().read().decode())["asset"]["value"]


def put_asset(key, value):
    C.request("PUT", "/admin/api/%s/themes/%s/assets.json" % (API, THEME),
              body=json.dumps({"asset": {"key": key, "value": value}}).encode(), headers=H)
    r = C.getresponse(); return r.status, r.read().decode()[:120]


REF = json.loads(get_asset("templates/collection.json"))["sections"]["collection_description_yuKzog"]
TARGETS = ["templates/collection.boho-furniture.json",
           "templates/collection.christmas.json",
           "templates/collection.new-year-2027.json"]

for key in TARGETS:
    J = json.loads(get_asset(key))
    if any((v or {}).get("type") == "collection-description" for v in J["sections"].values()):
        print(key, "already ok"); continue
    sec = json.loads(json.dumps(REF)); sec["type"] = "collection-description"
    J["sections"]["rw_desc_01"] = sec
    order = [o for o in J["order"] if o in J["sections"]]
    pos = order.index("product-grid") + 1 if "product-grid" in order else len(order)
    order.insert(pos, "rw_desc_01")
    J["order"] = order
    print(key, "order ->", order)
    if APPLY:
        st, msg = put_asset(key, json.dumps(J, ensure_ascii=False))
        print("  put:", st)
        back = json.loads(get_asset(key))
        print("  readback:", back["order"])
