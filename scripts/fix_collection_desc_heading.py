# -*- coding: utf-8 -*-
"""Read snippets/truncate-text.liquid and patch templates/collection.json:
  - the description section's heading is hardcoded "Bedroom Furniture" and shown on
    every collection page -> blank it and turn show_heading off (falls back to nothing).
"""
import http.client, io, json, os, ssl, sys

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


def rest(method, path, body=None):
    C = http.client.HTTPSConnection("127.0.0.1", 7890, context=CTX, timeout=90)
    C.set_tunnel(SHOP, 443)
    b = ("grant_type=client_credentials&client_id=%s&client_secret=%s"
         % (env["SHOPIFY_CLIENT_ID"], env["SHOPIFY_CLIENT_SECRET"])).encode()
    C.request("POST", "/admin/oauth/access_token", body=b,
              headers={"Content-Type": "application/x-www-form-urlencoded"})
    tok = json.loads(C.getresponse().read().decode())["access_token"]
    C.request(method, path, body=body,
              headers={"X-Shopify-Access-Token": tok, "Content-Type": "application/json"})
    r = C.getresponse()
    return r.status, r.read().decode()


st, body = rest("GET", "/admin/api/%s/themes/%s/assets.json?asset[key]=snippets/truncate-text.liquid" % (API, THEME))
if st == 200:
    v = json.loads(body)["asset"]["value"]
    io.open(os.path.join(DIST, "truncate-text.liquid.txt"), "w", encoding="utf-8").write(v)
    print("truncate-text.liquid:", len(v), "chars")
    print(v[:1800])
else:
    print("truncate-text.liquid ->", st)

st, body = rest("GET", "/admin/api/%s/themes/%s/assets.json?asset[key]=templates/collection.json" % (API, THEME))
tpl = json.loads(json.loads(body)["asset"]["value"])
sec = tpl["sections"]["collection_description_yuKzog"]["settings"]
print("\nbefore:", {k: sec.get(k) for k in ("heading", "show_heading", "number_of_lines_shown", "heading_tag")})

if "--apply" in sys.argv:
    io.open(os.path.join(DIST, "collection.json.bak"), "w", encoding="utf-8").write(
        json.dumps(tpl, ensure_ascii=False, indent=1))
    sec["heading"] = ""
    sec["show_heading"] = False
    sec["number_of_lines_shown"] = "none"
    payload = json.dumps({"asset": {"key": "templates/collection.json",
                                    "value": json.dumps(tpl, ensure_ascii=False)}}).encode()
    st, body = rest("PUT", "/admin/api/%s/themes/%s/assets.json" % (API, THEME), payload)
    print("put ->", st, body[:120])
    st, body = rest("GET", "/admin/api/%s/themes/%s/assets.json?asset[key]=templates/collection.json" % (API, THEME))
    back = json.loads(json.loads(body)["asset"]["value"])["sections"]["collection_description_yuKzog"]["settings"]
    print("after:", {k: back.get(k) for k in ("heading", "show_heading", "number_of_lines_shown")})
else:
    print("dry run; add --apply")
