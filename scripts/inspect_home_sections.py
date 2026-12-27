# -*- coding: utf-8 -*-
"""Inspect the sections available in the theme and the schema of the section type
already used to link pages on the homepage (section-items-list)."""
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


st, body = rest("/admin/api/%s/themes/%s/assets.json" % (API, THEME))
print("assets list ->", st)
secs = sorted(a["key"] for a in json.loads(body)["assets"] if a["key"].startswith("sections/"))
print("section files:", len(secs))
for s in secs:
    print("  ", s)

st, body = rest("/admin/api/%s/themes/%s/assets.json?asset[key]=sections/section-items-list.liquid"
                % (API, THEME))
if st == 200:
    v = json.loads(body)["asset"]["value"]
    m = re.search(r"\{%\s*schema\s*%\}(.*?)\{%\s*endschema\s*%\}", v, re.S)
    if m:
        sch = json.loads(m.group(1))
        print("\n--- section-items-list schema ---")
        print(json.dumps(sch, ensure_ascii=False, indent=1)[:3000])
else:
    print("section-items-list.liquid ->", st)
