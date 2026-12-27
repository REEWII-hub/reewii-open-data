# -*- coding: utf-8 -*-
"""Confirm templates/collection.json actually renders the collection description."""
import http.client, io, json, os, re, ssl

ROOT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat"
env = {}
for l in io.open(ROOT + r"\reewii-seo\.env", encoding="utf-8-sig").read().splitlines():
    if "=" in l:
        k, v = l.split("=", 1); env[k.strip()] = v.strip().strip('"')
SHOP = env["SHOPIFY_SHOP"].replace(".myshopify.com", "") + ".myshopify.com"
API = env["SHOPIFY_API_VERSION"]
THEME = env["SHOPIFY_THEME_ID"].split("/")[-1]
CTX = ssl.create_default_context(); CTX.check_hostname = False; CTX.verify_mode = ssl.CERT_NONE


def rest(path):
    C = http.client.HTTPSConnection("127.0.0.1", 7890, context=CTX, timeout=90)
    C.set_tunnel(SHOP, 443)
    b = ("grant_type=client_credentials&client_id=%s&client_secret=%s"
         % (env["SHOPIFY_CLIENT_ID"], env["SHOPIFY_CLIENT_SECRET"])).encode()
    C.request("POST", "/admin/oauth/access_token", body=b,
              headers={"Content-Type": "application/x-www-form-urlencoded"})
    tok = json.loads(C.getresponse().read().decode())["access_token"]
    C.request("GET", path, headers={"X-Shopify-Access-Token": tok})
    r = C.getresponse()
    return r.status, r.read().decode()


st, body = rest("/admin/api/%s/themes/%s/assets.json?asset[key]=templates/collection.json" % (API, THEME))
print("collection.json ->", st)
tpl = json.loads(json.loads(body)["asset"]["value"])
print("order:", tpl.get("order"))
for sid, s in tpl["sections"].items():
    print("  %-30s %-28s settings_keys=%s" % (sid[:30], s.get("type"), list((s.get("settings") or {}).keys())[:8]))
    if s.get("type") in ("collection-description", "main-collection-banner", "rw-collection-schema"):
        print("     ->", json.dumps(s.get("settings"), ensure_ascii=False)[:400])

for key in ["sections/collection-description.liquid", "sections/main-collection-banner.liquid"]:
    st, body = rest("/admin/api/%s/themes/%s/assets.json?asset[key]=%s" % (API, THEME, key))
    if st != 200:
        print(key, "->", st); continue
    v = json.loads(body)["asset"]["value"]
    hits = [m.start() for m in re.finditer(r"description", v)]
    print("\n%s: %d chars, 'description' occurrences=%d" % (key, len(v), len(hits)))
    for h in hits[:6]:
        print("   ...", v[max(0, h - 90):h + 90].replace("\n", " ")[:180])
