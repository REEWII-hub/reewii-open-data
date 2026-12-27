# -*- coding: utf-8 -*-
"""Find how collection FAQ is rendered and whether it is metafield-driven."""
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


st, body = rest("/admin/api/%s/themes/%s/assets.json?asset[key]=layout/theme.liquid" % (API, THEME))
v = json.loads(body)["asset"]["value"]
io.open(os.path.join(DIST, "theme.liquid.txt"), "w", encoding="utf-8").write(v)
print("theme.liquid:", len(v), "chars")
for m in re.finditer(r"render '([a-z0-9\-]+)'", v):
    if "faq" in m.group(1) or "schema" in m.group(1):
        print("  render:", m.group(1))
i = v.find("rw-collection")
print("\ncontext around rw-collection renders:")
for m in re.finditer(r"rw-[a-z0-9\-]+", v):
    pass
idx = [m.start() for m in re.finditer(r"rw-collection|faq", v, re.I)]
for k in idx[:6]:
    print("---", v[max(0, k - 260):k + 260].replace("\n", " ")[:520])
