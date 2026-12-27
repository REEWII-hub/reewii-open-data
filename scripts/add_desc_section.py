# -*- coding: utf-8 -*-
"""Add a collection-description section to the templates that lack one
(collection.price-band / collection.fall-decor) so the body copy actually renders."""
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


def conn():
    C = http.client.HTTPSConnection("127.0.0.1", 7890, context=CTX, timeout=180)
    C.set_tunnel(SHOP, 443)
    b = ("grant_type=client_credentials&client_id=%s&client_secret=%s"
         % (env["SHOPIFY_CLIENT_ID"], env["SHOPIFY_CLIENT_SECRET"])).encode()
    C.request("POST", "/admin/oauth/access_token", body=b,
              headers={"Content-Type": "application/x-www-form-urlencoded"})
    return C, json.loads(C.getresponse().read().decode())["access_token"]


C, tok = conn()
H = {"X-Shopify-Access-Token": tok, "Content-Type": "application/json"}
APPLY = "--apply" in sys.argv


def get_asset(key):
    C.request("GET", "/admin/api/%s/themes/%s/assets.json?asset[key]=%s" % (API, THEME, key), headers=H)
    r = C.getresponse(); d = json.loads(r.read().decode())
    return d["asset"]["value"]


def put_asset(key, value):
    body = json.dumps({"asset": {"key": key, "value": value}}).encode()
    C.request("PUT", "/admin/api/%s/themes/%s/assets.json" % (API, THEME), body=body, headers=H)
    r = C.getresponse(); raw = r.read().decode()
    return r.status, raw[:200]


# reference config: the description section that already works on templates/collection.json
ref = json.loads(get_asset("templates/collection.json"))
REF = ref["sections"]["collection_description_yuKzog"]
print("reference settings keys:", sorted(REF.get("settings", {}).keys()))
print("reference:", json.dumps(REF)[:400])

TARGETS = {
    "templates/collection.price-band.json": ("rw_desc_01", ["product-grid"]),
    "templates/collection.fall-decor.json": ("rw_desc_01", ["fall_editorial_quote"]),
}

for key, (sid, after) in TARGETS.items():
    J = json.loads(get_asset(key))
    if sid in J["sections"]:
        print("%s: already has %s, skipping" % (key, sid))
        continue
    sec = json.loads(json.dumps(REF))
    sec["type"] = "collection-description"
    J["sections"][sid] = sec
    order = [o for o in J["order"] if o in J["sections"]]
    pos = max(order.index(a) for a in after if a in order) + 1 if any(a in order for a in after) else len(order)
    order.insert(pos, sid)
    J["order"] = order
    print("\n%s -> order: %s" % (key, J["order"]))
    print("  settings:", json.dumps(sec.get("settings", {}))[:300])
    if APPLY:
        st, msg = put_asset(key, json.dumps(J, ensure_ascii=False))
        print("  put:", st, msg[:160])
        back = json.loads(get_asset(key))
        print("  readback order:", back["order"])
