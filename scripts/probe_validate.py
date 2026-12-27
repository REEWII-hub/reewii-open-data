# -*- coding: utf-8 -*-
"""Add one probe at a time to templates/collection.json and print the 422 body to find the rejected section."""
import io, json, ssl, http.client, copy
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


def put_raw(key, value):
    C.request("PUT", "/admin/api/%s/themes/%s/assets.json" % (API, THEME),
              body=json.dumps({"asset": {"key": key, "value": value}}).encode(), headers=H)
    r = C.getresponse(); return r.status, r.read().decode()


def get(key):
    C.request("GET", "/admin/api/%s/themes/%s/assets.json?asset[key]=%s" % (API, THEME, key), headers=H)
    r = C.getresponse(); raw = r.read().decode()
    return json.loads(raw)["asset"]["value"] if r.status == 200 else None


base = json.loads(get("templates/collection.json"))
junk = [k for k in base["sections"] if k.startswith("rw_t") or k.startswith("probe_")]
for k in junk:
    base["sections"].pop(k, None)
base["order"] = [k for k in base["order"] if k in base["sections"]]
print("clean order:", base["order"])
base_order = base["order"]

for name in ["rw-t1", "rw-t2", "rw-t3", "rw-t4", "rw-t5", "rw-t6", "rw-related-collections"]:
    doc = copy.deepcopy(base)
    key = "probe_" + name.replace("-", "_")
    doc["sections"][key] = {"type": name}
    doc["order"] = [key] + base_order
    st, body = put_raw("templates/collection.json", json.dumps(doc, ensure_ascii=True, indent=2))
    note = body[:220].replace("\n", " ")
    if st == 200:
        # revert immediately so next probe starts clean
        put_raw("templates/collection.json", json.dumps(base, ensure_ascii=True, indent=2))
    print("%-24s %s %s" % (name, st, note))
