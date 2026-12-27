# -*- coding: utf-8 -*-
"""Place probe blocks at head / middle / tail of templates/collection.json order to test positional rendering."""
import io, json, ssl, http.client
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
H = {"X-Shopify-Access-Token": tok, "Content-Type": "application/json"}


def put(key, value):
    C.request("PUT", "/admin/api/%s/themes/%s/assets.json" % (API, THEME),
              body=json.dumps({"asset": {"key": key, "value": value}}).encode(), headers=H)
    r = C.getresponse(); return r.status, r.read().decode()


def get(key):
    C.request("GET", "/admin/api/%s/themes/%s/assets.json?asset[key]=%s" % (API, THEME, key), headers=H)
    r = C.getresponse(); raw = r.read().decode()
    return json.loads(raw)["asset"]["value"] if r.status == 200 else None


doc = json.loads(get("templates/collection.json"))
for k in [k for k in doc["sections"] if k.startswith("rw_t")]:
    doc["sections"].pop(k)
core = [k for k in doc["order"] if k in doc["sections"] and not k.startswith("rw_t")]
doc["sections"]["rw_t1_block"] = {"type": "rw-t1"}
doc["sections"]["rw_t2_block"] = {"type": "rw-t2"}
doc["sections"]["rw_t3_block"] = {"type": "rw-t3"}
order = list(core)
order.insert(0, "rw_t1_block")            # head
mid = order.index("product-grid") + 1 if "product-grid" in order else len(order) // 2
order.insert(mid, "rw_t2_block")          # right after the product grid
order.append("rw_t3_block")               # tail
doc["order"] = order
st, body = put("templates/collection.json", json.dumps(doc, ensure_ascii=True, indent=2))
print("put:", st)
print("order:", json.loads(get("templates/collection.json"))["order"])
