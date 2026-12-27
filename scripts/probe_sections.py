# -*- coding: utf-8 -*-
"""Upload 6 probe sections and add them all to templates/collection.json to bisect what makes a section vanish."""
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
    r = C.getresponse(); r.read(); return r.status


def get(key):
    C.request("GET", "/admin/api/%s/themes/%s/assets.json?asset[key]=%s" % (API, THEME, key), headers=H)
    r = C.getresponse(); raw = r.read().decode()
    return json.loads(raw)["asset"]["value"] if r.status == 200 else None


SCHEMA_EMPTY = '{% schema %}\n{ "name": "Probe P", "settings": [] }\n{% endschema %}\n'
SCHEMA_FULL = ('{% schema %}\n{ "name": "Probe F", "settings": [ '
               '{ "type": "text", "id": "heading", "label": "Heading", "default": "Related collections" }, '
               '{ "type": "range", "id": "max_links", "label": "Max links", "min": 4, "max": 12, "step": 2, "default": 8 } ] }\n{% endschema %}\n')

variants = {
    "rw-t1": '<div>T1PLAIN</div>\n' + SCHEMA_EMPTY,
    "rw-t2": '<div>T2FULLSCHEMA</div>\n' + SCHEMA_FULL,
    "rw-t3": '{%- liquid\n  assign h = collection.handle\n-%}\n<div>T3LIQ {{ h }}</div>\n' + SCHEMA_EMPTY,
    "rw-t4": ('{%- liquid\n  assign styles = "boho,glam,japandi" | split: ","\n  assign style = ""\n'
              '  for s in styles\n    if h == s\n      assign style = s\n      break\n    endif\n  endfor\n-%}\n'
              '<div>T4LOOP break-ok style={{ style }}</div>\n') + SCHEMA_EMPTY,
    "rw-t5": ('{%- liquid\n  assign hub = "boho-home-furniture"\n  assign t = collections[hub].title\n'
              '  assign exists = collections[hub]\n-%}\n<div>T5LOOKUP [{{ t }}] [{{ exists.title }}]</div>\n') + SCHEMA_EMPTY,
    "rw-t6": ('{%- liquid\n  assign h = collection.handle\n  assign styles = "boho,glam,japandi,modern" | split: ","\n'
              '  assign style = ""\n  for s in styles\n    assign probe = s | append: "-"\n'
              '    if h == s or h contains probe\n      assign style = s\n      break\n    endif\n  endfor\n'
              '  assign rest = ""\n  if style != ""\n    assign cut = style | append: "-"\n    assign rest = h | remove_first: cut\n  endif\n'
              '  assign hub = style | append: "-home-furniture"\n  assign hubt = collections[hub].title\n-%}\n'
              '<div>T6FULL h=[{{ h }}] style=[{{ style }}] rest=[{{ rest }}] hub=[{{ hub }}] hubt=[{{ hubt }}] setting=[{{ section.settings.max_links }}]</div>\n')
              + SCHEMA_FULL,
}
for name, body in variants.items():
    print(name, "put", put("sections/%s.liquid" % name, body))

doc = json.loads(get("templates/collection.json"))
order = [k for k in doc["order"] if not k.startswith("rw-t") and k != "rw_test_01"]
for i, name in enumerate(variants):
    key = name.replace("-", "_")
    doc["sections"][key] = {"type": name}
    order.insert(0, key)
doc["order"] = order
print("template put:", put("templates/collection.json", json.dumps(doc, ensure_ascii=True, indent=2)))
back = json.loads(get("templates/collection.json"))
print("order head:", back["order"][:8])
