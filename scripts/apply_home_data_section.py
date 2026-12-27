# -*- coding: utf-8 -*-
"""Upload the rw-home-data-pages section and insert one instance into templates/index.json.

  python apply_home_data_section.py --dry
  python apply_home_data_section.py --apply
"""
import base64, http.client, io, json, os, ssl, sys, time

ROOT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat"
DIST = os.path.join(ROOT, "reewii-open-data", "dist")
SEC_PATH = os.path.join(DIST, "rw-home-data-pages.liquid")
SEC_KEY = "sections/rw-home-data-pages.liquid"
SEC_ID = "rw_data_pages_01"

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


liquid = io.open(SEC_PATH, encoding="utf-8").read()
st, body = rest("GET", "/admin/api/%s/themes/%s/assets.json?asset[key]=templates/index.json" % (API, THEME))
if st != 200:
    sys.exit("index.json read failed %s %s" % (st, body[:200]))
tpl_val = json.loads(body)["asset"]["value"]
io.open(os.path.join(DIST, "index.json.bak"), "w", encoding="utf-8").write(tpl_val)
tpl = json.loads(tpl_val)

order = tpl.get("order") or list(tpl["sections"].keys())
if SEC_ID in tpl["sections"]:
    print("section already present, will overwrite settings only")

tpl["sections"][SEC_ID] = {
    "type": "rw-home-data-pages",
    "settings": {
        "heading": "Sizing and clearance guides",
        "lede": "The measurements that decide whether a piece fits, published as reference pages and as a downloadable dataset.",
        "note": "Figures are compiled from manufacturer specifications and standard building dimensions. Measure your own room before ordering.",
    },
}
if SEC_ID not in order:
    # place it right before the video section, i.e. after the last content block
    anchor = "video_6gNPDt"
    if anchor in order:
        order.insert(order.index(anchor), SEC_ID)
    else:
        order.append(SEC_ID)
tpl["order"] = order

print("sections before/after: %d -> %d" % (len(json.loads(tpl_val)["sections"]), len(tpl["sections"])))
print("order:", order)
new_val = json.dumps(tpl, ensure_ascii=False)
print("index.json bytes:", len(tpl_val), "->", len(new_val))

if "--apply" not in sys.argv:
    print("dry run; add --apply")
    sys.exit()

# 1. section file
payload = json.dumps({"asset": {"key": SEC_KEY,
                               "value": liquid}}).encode()
st, body = rest("PUT", "/admin/api/%s/themes/%s/assets.json" % (API, THEME), payload)
print("section put ->", st, body[:120])
if st not in (200, 201):
    sys.exit("section upload failed")

# 2. template
payload = json.dumps({"asset": {"key": "templates/index.json", "value": new_val}}).encode()
st, body = rest("PUT", "/admin/api/%s/themes/%s/assets.json" % (API, THEME), payload)
print("template put ->", st, body[:120])
if st not in (200, 201):
    sys.exit("template upload failed")

# 3. read back
st, body = rest("GET", "/admin/api/%s/themes/%s/assets.json?asset[key]=templates/index.json" % (API, THEME))
back = json.loads(json.loads(body)["asset"]["value"])
print("readback: sections=%d has_section=%s in_order=%s" %
      (len(back["sections"]), SEC_ID in back["sections"], SEC_ID in (back.get("order") or [])))
st, body = rest("GET", "/admin/api/%s/themes/%s/assets.json?asset[key]=%s" % (API, THEME, SEC_KEY))
print("section readback ->", st, "bytes:", len(json.loads(body)["asset"]["value"]))
