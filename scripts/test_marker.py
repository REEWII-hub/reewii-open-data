# -*- coding: utf-8 -*-
"""Minimal marker section + insert into templates/collection.json, to test whether JSON template blocks render."""
import io, json, ssl, http.client, sys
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
    r = C.getresponse()
    body = r.read()
    return r.status, len(body)


def get(key):
    C.request("GET", "/admin/api/%s/themes/%s/assets.json?asset[key]=%s" % (API, THEME, key), headers=H)
    r = C.getresponse(); raw = r.read().decode()
    return json.loads(raw)["asset"]["value"] if r.status == 200 else None


MARKER = """<div style="padding:24px;background:#ff0;font-size:22px" id="rw-test-marker">TESTMARKER-OK live render works</div>
{% schema %}
{ "name": "RW test marker", "settings": [] }
{% endschema %}
"""
print("put section:", put("sections/rw-test-marker.liquid", MARKER))

doc = json.loads(get("templates/collection.json"))
doc["sections"]["rw_test_01"] = {"type": "rw-test-marker"}
order = [k for k in doc["order"] if k != "rw_test_01"]
order.insert(0, "rw_test_01")
doc["order"] = order
print("put template:", put("templates/collection.json", json.dumps(doc, ensure_ascii=True, indent=2)))

back = json.loads(get("templates/collection.json"))
print("order head:", back["order"][:4])
print("has marker block:", "rw_test_01" in back["sections"])
