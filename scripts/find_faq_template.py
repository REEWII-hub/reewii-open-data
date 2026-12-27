# -*- coding: utf-8 -*-
"""Find which template files reference rw-collection-faq, and list every collection template's sections."""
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


def get(key):
    C.request("GET", "/admin/api/%s/themes/%s/assets.json?asset[key]=%s" % (API, THEME, key), headers=H)
    r = C.getresponse(); raw = r.read().decode()
    return json.loads(raw)["asset"]["value"] if r.status == 200 else None


C.request("GET", "/admin/api/%s/themes/%s/assets.json" % (API, THEME), headers=H)
keys = [a["key"] for a in json.loads(C.getresponse().read().decode())["assets"]]
tpls = [k for k in keys if k.startswith("templates/collection") and k.endswith(".json")]
print("templates:", len(tpls))
for k in tpls:
    v = get(k)
    doc = json.loads(v)
    types = [(sid, (s or {}).get("type")) for sid, s in (doc.get("sections") or {}).items()]
    has_faq = any("faq" in (t or "") for _, t in types)
    has_rel = any("rw-related" in (t or "") for _, t in types)
    if has_faq or has_rel:
        print("%-48s faq=%s rel=%s  order=%s" % (k.replace("templates/", ""), has_faq, has_rel,
                                                 doc.get("order")))
