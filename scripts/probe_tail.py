# -*- coding: utf-8 -*-
"""Test tail placement with fresh files + install production related-collections under a fresh name."""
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


# 1. fresh tail probe
print("tail probe:", put("sections/rw-tail-probe.liquid",
      '<div>PROBE_TAIL_OK</div>\n{% schema %}\n{ "name": "RW tail probe", "settings": [] }\n{% endschema %}\n')[0])

# 2. production section under a fresh, clean name
prod = io.open(ROOT + r"\reewii-open-data\dist\rw-related-collections.liquid", encoding="utf-8").read()
print("prod v2:", put("sections/rw-related-next.liquid", prod)[0])

doc = json.loads(get("templates/collection.json"))
for k in [k for k in doc["sections"] if k.startswith("blk_") or k.startswith("rw_")]:
    doc["sections"].pop(k)
core = [k for k in doc["order"] if k in doc["sections"]]
doc["sections"]["blk_tail_probe"] = {"type": "rw-tail-probe"}
doc["sections"]["blk_rel_next"] = {"type": "rw-related-next",
                                   "settings": {"heading": "Related collections", "max_links": 8}}
doc["order"] = core + ["blk_tail_probe", "blk_rel_next"]
st, body = put("templates/collection.json", json.dumps(doc, ensure_ascii=True, indent=2))
print("template:", st, body[:80])
print("order:", json.loads(get("templates/collection.json"))["order"])
