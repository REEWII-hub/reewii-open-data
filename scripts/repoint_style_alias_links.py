# -*- coding: utf-8 -*-
"""Repoint hardcoded alias collection links inside the two style-hub sections to their
canonical hub, then (with --apply) PUT them back."""
import http.client, io, json, re, ssl, sys

ROOT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat"
env = {}
for l in io.open(ROOT + r"\reewii-seo\.env", encoding="utf-8-sig").read().splitlines():
    if "=" in l:
        k, v = l.split("=", 1); env[k.strip()] = v.strip().strip('"')
SHOP = env["SHOPIFY_SHOP"].replace(".myshopify.com", "") + ".myshopify.com"
API = env["SHOPIFY_API_VERSION"]
THEME = env["SHOPIFY_THEME_ID"].split("/")[-1]
CTX = ssl.create_default_context(); CTX.check_hostname = False; CTX.verify_mode = ssl.CERT_NONE
APPLY = "--apply" in sys.argv
import rwsock; C = rwsock.connect(SHOP, CTX)
b = ("grant_type=client_credentials&client_id=%s&client_secret=%s"
     % (env["SHOPIFY_CLIENT_ID"], env["SHOPIFY_CLIENT_SECRET"])).encode()
C.request("POST", "/admin/oauth/access_token", body=b,
          headers={"Content-Type": "application/x-www-form-urlencoded"})
tok = json.loads(C.getresponse().read().decode())["access_token"]
H = {"X-Shopify-Access-Token": tok, "Content-Type": "application/json"}

MAP = {"japandi": "japandi-home-furniture",
       "contemporary": "contemporary-home-furniture",
       "mid-century-modern": "mid-century-modern-home-furniture",
       "boho-furniture": "boho-home-furniture"}
FILES = ["sections/page-shop-by-style.liquid", "sections/page-style-hub.liquid"]


def get(key):
    C.request("GET", "/admin/api/%s/themes/%s/assets.json?asset[key]=%s" % (API, THEME, key), headers=H)
    return json.loads(C.getresponse().read().decode())["asset"]["value"]


def put(key, val):
    C.request("PUT", "/admin/api/%s/themes/%s/assets.json" % (API, THEME),
              body=json.dumps({"asset": {"key": key, "value": val}}).encode(), headers=H)
    r = C.getresponse(); r.read(); return r.status


for key in FILES:
    v = get(key)
    total = 0
    for alias, hub in MAP.items():
        pat = re.compile(r"collections/%s(?=[\"'#?])" % re.escape(alias))
        v, n = pat.subn("collections/" + hub, v)
        if n:
            print("%-40s %-22s -> %-32s x%d" % (key, alias, hub, n))
        total += n
    print(key, "replacements:", total)
    if APPLY and total:
        st = put(key, v)
        back = get(key)
        still = sum(len(re.findall(r"collections/%s(?=[\"'#?])" % re.escape(a), back)) for a in MAP)
        print("   put:", st, "remaining aliases:", still)
