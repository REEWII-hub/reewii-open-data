# -*- coding: utf-8 -*-
"""One-variable-at-a-time probe grid to find what makes a section vanish."""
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


S_EMPTY = '{% schema %}\n{ "name": "PRB", "settings": [] }\n{% endschema %}\n'
S_TEXT = '{% schema %}\n{ "name": "PRB", "settings": [ { "type": "text", "id": "heading", "label": "Heading", "default": "H" } ] }\n{% endschema %}\n'
S_RANGE = '{% schema %}\n{ "name": "PRB", "settings": [ { "type": "range", "id": "maxn", "label": "Max", "min": 4, "max": 12, "step": 2, "default": 8 } ] }\n{% endschema %}\n'
S_PRESET = ('{% schema %}\n{ "name": "PRB", "settings": [], "presets": [ { "name": "PRB" } ] }\n'
            '{% endschema %}\n')

variants = {
    "rw-pa": ("<div>PROBE_A_CTRL</div>\n", S_EMPTY),
    "rw-pb": ("<div>PROBE_B_TEXT</div>\n", S_TEXT),
    "rw-pc": ("<div>PROBE_C_RANGE</div>\n", S_RANGE),
    "rw-pd": ("<div>PROBE_D_PRESET</div>\n", S_PRESET),
    "rw-pe": ("{%- liquid assign hh = collection.handle -%}\n<div>PROBE_E_LIQ1 [{{ hh }}]</div>\n", S_EMPTY),
    "rw-pf": ("{%- liquid\n  assign hh = collection.handle\n-%}\n<div>PROBE_F_LIQ2 [{{ hh }}]</div>\n", S_EMPTY),
    "rw-pg": ("<div>PROBE_G_OUT [{{ collection.handle }}]</div>\n", S_EMPTY),
    "rw-ph": ("{% assign hh = collection.handle %}\n<div>PROBE_H_PLAINTAG [{{ hh }}]</div>\n", S_EMPTY),
}
for name, (body, sch) in variants.items():
    st, _ = put("sections/%s.liquid" % name, body + sch)
    print(name, st)

doc = json.loads(get("templates/collection.json"))
for k in [k for k in doc["sections"] if k.startswith("rw_") and k != "rw_related_01"]:
    doc["sections"].pop(k)
core = [k for k in doc["order"] if k in doc["sections"] and k != "rw_related_01"]
head = []
for name in variants:
    key = "blk_" + name.replace("-", "_")
    doc["sections"][key] = {"type": name}
    head.append(key)
doc["order"] = head + core
st, body = put("templates/collection.json", json.dumps(doc, ensure_ascii=True, indent=2))
print("template:", st, "| order head:", json.loads(get("templates/collection.json"))["order"][:9])
