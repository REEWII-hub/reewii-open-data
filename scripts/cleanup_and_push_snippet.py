# -*- coding: utf-8 -*-
"""1) push rebalanced snippet  2) strip all probe/dead blocks from templates/collection*.json  3) delete probe assets."""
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


def delete(key):
    C.request("DELETE", "/admin/api/%s/themes/%s/assets.json?asset[key]=%s" % (API, THEME, key), headers=H)
    r = C.getresponse(); r.read(); return r.status


# 1. snippet
snip = io.open(ROOT + r"\reewii-open-data\dist\rw-related-collections-snippet.liquid", encoding="utf-8").read()
print("snippet:", put("snippets/rw-related-collections.liquid", snip))

# 2. clean templates
C.request("GET", "/admin/api/%s/themes/%s/assets.json" % (API, THEME), headers=H)
r = C.getresponse()
assets = [a["key"] for a in json.loads(r.read().decode())["assets"]]
templates = [k for k in assets if k.startswith("templates/collection") and k.endswith(".json")]
print("collection templates:", len(templates))
JUNK = lambda k: (k.startswith("blk_") or k.startswith("rw_t") or k.startswith("rw_related")
                  or k.startswith("probe_") or k.startswith("rw_rel"))
cleaned = 0
for key in templates:
    raw = get(key)
    if not raw:
        continue
    doc = json.loads(raw)
    junk = [k for k in doc.get("sections", {}) if JUNK(k)]
    if not junk and not any(JUNK(k) for k in doc.get("order", [])):
        continue
    for k in junk:
        doc["sections"].pop(k, None)
    doc["order"] = [k for k in doc["order"] if k not in junk]
    st = put(key, json.dumps(doc, ensure_ascii=True, indent=2))
    cleaned += 1
    print("  cleaned", key, st)
print("templates cleaned:", cleaned)

# 3. delete probe assets
for k in ["sections/rw-test-marker.liquid", "sections/rw-tail-probe.liquid",
          "sections/rw-related-next.liquid", "sections/rw-related-collections.liquid"] + \
         ["sections/rw-t%d.liquid" % i for i in range(1, 7)] + \
         ["sections/rw-p%s.liquid" % c for c in "abcdefgh"]:
    print("del", k, delete(k))
