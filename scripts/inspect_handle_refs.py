# -*- coding: utf-8 -*-
"""Show how the theme templates reference the handles we plan to remove/rename."""
import http.client, io, json, os, re, ssl

ROOT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat"
DIST = os.path.join(ROOT, "reewii-open-data", "dist")
env = {}
for l in io.open(ROOT + r"\reewii-seo\.env", encoding="utf-8-sig").read().splitlines():
    if "=" in l:
        k, v = l.split("=", 1); env[k.strip()] = v.strip().strip('"')
SHOP = env["SHOPIFY_SHOP"].replace(".myshopify.com", "") + ".myshopify.com"
API = env["SHOPIFY_API_VERSION"]
THEME = env["SHOPIFY_THEME_ID"].split("/")[-1]
CTX = ssl.create_default_context(); CTX.check_hostname = False; CTX.verify_mode = ssl.CERT_NONE
C = http.client.HTTPSConnection("127.0.0.1", 7890, context=CTX, timeout=90)
C.set_tunnel(SHOP, 443)
b = ("grant_type=client_credentials&client_id=%s&client_secret=%s"
     % (env["SHOPIFY_CLIENT_ID"], env["SHOPIFY_CLIENT_SECRET"])).encode()
C.request("POST", "/admin/oauth/access_token", body=b,
          headers={"Content-Type": "application/x-www-form-urlencoded"})
TOK = json.loads(C.getresponse().read().decode())["access_token"]


def get(key):
    C2 = http.client.HTTPSConnection("127.0.0.1", 7890, context=CTX, timeout=90)
    C2.set_tunnel(SHOP, 443)
    C2.request("GET", "/admin/api/%s/themes/%s/assets.json?asset[key]=%s" % (API, THEME, key),
               headers={"X-Shopify-Access-Token": TOK})
    r = C2.getresponse()
    if r.status != 200:
        return None
    return json.loads(r.read().decode())["asset"]["value"]


for key, needles in [
    ("templates/collection.christmas.json", ["holiday-gifts"]),
    ("templates/page.inspiration-home-office.json", ["japandi-home-office-desks"]),
    ("templates/collection.fall-decor.json", ["fall-wall-mantel"]),
    ("sections/fall-space-tiles.liquid", ["fall-wall-mantel"]),
    ("templates/index.json", ["fall-wall-mantel", "holiday-gifts", "seasonal-decor"]),
    ("templates/page.fall.json", ["fall-wall-mantel"]),
]:
    v = get(key)
    if v is None:
        print("%-46s MISSING" % key); continue
    io.open(os.path.join(DIST, os.path.basename(key) + ".txt"), "w", encoding="utf-8").write(v)
    print("\n== %s (%d chars)" % (key, len(v)))
    for n in needles:
        for m in re.finditer(re.escape(n), v):
            s = max(0, m.start() - 220)
            print("   ...", v[s:m.start() + 200].replace("\n", " ")[-380:])
