# -*- coding: utf-8 -*-
"""Dump rw-home-guide.liquid + rw-home-intro.liquid and show how a section instance
looks in index.json (for the item-list section that already links pages)."""
import http.client, io, json, os, re, ssl, sys

ROOT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat"
OUT = os.path.join(ROOT, "reewii-open-data", "dist")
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


for key in ["sections/rw-home-guide.liquid", "sections/rw-home-intro.liquid"]:
    st, body = rest("/admin/api/%s/themes/%s/assets.json?asset[key]=%s" % (API, THEME, key))
    print("=" * 20, key, st)
    if st != 200:
        continue
    v = json.loads(body)["asset"]["value"]
    fn = os.path.join(OUT, os.path.basename(key).replace(".liquid", ".liquid.txt"))
    io.open(fn, "w", encoding="utf-8").write(v)
    print("chars:", len(v), "-> saved", os.path.basename(fn))
    m = re.search(r"\{%-?\s*schema\s*-?%\}(.*?)\{%-?\s*endschema", v, re.S)
    if m:
        raw = m.group(1)
        raw = re.sub(r",(\s*[}\]])", r"\1", raw)  # drop trailing commas
        try:
            sch = json.loads(raw)
            print("schema name:", sch.get("name"))
            print("settings:", [s.get("id") for s in sch.get("settings", [])])
            for b_ in sch.get("blocks", []) or []:
                print("  block:", b_.get("type"), [s.get("id") for s in b_.get("settings", [])])
        except Exception as e:
            print("schema parse fail:", e, raw[:400])
