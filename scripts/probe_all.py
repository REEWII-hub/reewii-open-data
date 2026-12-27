# -*- coding: utf-8 -*-
"""Insert all 6 probes into templates/collection.json (single page load reveals which variants survive)."""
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
for k in [k for k in doc["sections"] if k.startswith("rw_t") or k.startswith("probe_")]:
    doc["sections"].pop(k)
doc["order"] = [k for k in doc["order"] if k in doc["sections"]]

for i in range(1, 7):
    key = "rw_t%d_block" % i
    doc["sections"][key] = {"type": "rw-t%d" % i}
# put probes at the very end so scrolling to bottom shows them together with rw_related_01
doc["order"] = doc["order"] + ["rw_t%d_block" % i for i in range(1, 7)]
st, body = put("templates/collection.json", json.dumps(doc, ensure_ascii=True, indent=2))
print("put:", st, body[:120])
print("order tail:", json.loads(get("templates/collection.json"))["order"][-8:])
