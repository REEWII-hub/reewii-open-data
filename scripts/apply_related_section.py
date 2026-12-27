# -*- coding: utf-8 -*-
"""Deploy sections/rw-related-collections.liquid and add it to every collection template."""
import http.client, io, json, os, ssl, sys, time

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
APPLY = "--apply" in sys.argv
KEY = "sections/rw-related-collections.liquid"
BLOCK_ID = "rw_related_01"


def conn():
    C = http.client.HTTPSConnection("127.0.0.1", 7890, context=CTX, timeout=180)
    C.set_tunnel(SHOP, 443)
    b = ("grant_type=client_credentials&client_id=%s&client_secret=%s"
         % (env["SHOPIFY_CLIENT_ID"], env["SHOPIFY_CLIENT_SECRET"])).encode()
    C.request("POST", "/admin/oauth/access_token", body=b,
              headers={"Content-Type": "application/x-www-form-urlencoded"})
    tok = json.loads(C.getresponse().read().decode())["access_token"]
    return C, {"X-Shopify-Access-Token": tok, "Content-Type": "application/json"}


C, H = conn()


def rest(method, path, body=None):
    C.request(method, path, body=json.dumps(body).encode() if body else None, headers=H)
    r = C.getresponse()
    raw = r.read().decode()
    return r.status, raw


def get_asset(key):
    st, raw = rest("GET", "/admin/api/%s/themes/%s/assets.json?asset[key]=%s" % (API, THEME, key))
    if st != 200:
        return None
    return json.loads(raw)["asset"]["value"]


def put_asset(key, value, backup=True):
    if backup:
        old = get_asset(key)
        if old is not None:
            name = key.split("/")[-1]
            io.open(os.path.join(DIST, name + ".bak"), "w", encoding="utf-8").write(old)
    st, raw = rest("PUT", "/admin/api/%s/themes/%s/assets.json" % (API, THEME),
                   {"asset": {"key": key, "value": value}})
    return st, raw[:160]


def main():
    liquid = io.open(os.path.join(DIST, "rw-related-collections.liquid"), encoding="utf-8").read()
    print("section file bytes:", len(liquid.encode()), "apply=", APPLY)
    if not APPLY:
        st, raw = rest("GET", "/admin/api/%s/themes/%s/assets.json" % (API, THEME))
        keys = [a["key"] for a in json.loads(raw)["assets"]]
        print("collection templates:",
              [k for k in keys if k.startswith("templates/collection") and k.endswith(".json")])
        return

    st, raw = put_asset(KEY, liquid, backup=False)
    print("upload section ->", st, "readback bytes:", len((get_asset(KEY) or "").encode()))

    st, raw = rest("GET", "/admin/api/%s/themes/%s/assets.json" % (API, THEME))
    keys = [a["key"] for a in json.loads(raw)["assets"]]
    targets = [k for k in keys if k.startswith("templates/collection") and k.endswith(".json")]
    for key in targets:
        v = get_asset(key)
        if v is None:
            print("%-46s unreadable" % key); continue
        try:
            doc = json.loads(v)
        except Exception as e:
            print("%-46s bad json %s" % (key, e)); continue
        secs = doc.get("sections") or {}
        if any((s or {}).get("type") == "rw-related-collections" for s in secs.values()):
            print("%-46s already has it" % key); continue
        secs[BLOCK_ID] = {"type": "rw-related-collections",
                          "settings": {"heading": "Related collections", "max_links": 8}}
        doc["sections"] = secs
        order = doc.get("order") or []
        if BLOCK_ID not in order:
            order.append(BLOCK_ID)
        doc["order"] = order
        st, raw = put_asset(key, json.dumps(doc, ensure_ascii=True, indent=2))
        back = json.loads(get_asset(key) or "{}")
        ok = any((s or {}).get("type") == "rw-related-collections"
                 for s in (back.get("sections") or {}).values())
        print("%-46s put=%s present=%s sections=%d" % (key, st, ok, len(back.get("sections") or {})))
        time.sleep(0.5)


if __name__ == "__main__":
    main()
