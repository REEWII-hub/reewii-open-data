# -*- coding: utf-8 -*-
"""Which sections do collection templates use, and which custom card snippets exist?"""
import http.client, io, json, ssl, re, collections

ROOT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat"
OUT = ROOT + r"\reewii-open-data\dist"
env = {}
for l in io.open(ROOT + r"\reewii-seo\.env", encoding="utf-8-sig").read().splitlines():
    if "=" in l:
        k, v = l.split("=", 1); env[k.strip()] = v.strip().strip('"')
SHOP = env["SHOPIFY_SHOP"].replace(".myshopify.com", "") + ".myshopify.com"
API = env["SHOPIFY_API_VERSION"]
THEME = env["SHOPIFY_THEME_ID"].split("/")[-1]
CTX = ssl.create_default_context(); CTX.check_hostname = False; CTX.verify_mode = ssl.CERT_NONE
import rwsock; C = rwsock.connect(SHOP, CTX)
b = ("grant_type=client_credentials&client_id=%s&client_secret=%s"
     % (env["SHOPIFY_CLIENT_ID"], env["SHOPIFY_CLIENT_SECRET"])).encode()
C.request("POST", "/admin/oauth/access_token", body=b,
          headers={"Content-Type": "application/x-www-form-urlencoded"})
tok = json.loads(C.getresponse().read().decode())["access_token"]
H = {"X-Shopify-Access-Token": tok, "Content-Type": "application/json"}

C.request("GET", "/admin/api/%s/themes/%s/assets.json" % (API, THEME), headers=H)
keys = [a["key"] for a in json.loads(C.getresponse().read().decode())["assets"]]
ctpl = [k for k in keys if re.match(r"templates/collection.*\.json$", k)]
print("collection templates:", len(ctpl))

def get(k):
    C.request("GET", "/admin/api/%s/themes/%s/assets.json?asset[key]=%s" % (API, THEME, k), headers=H)
    return json.loads(C.getresponse().read().decode())["asset"].get("value") or ""

usage = collections.Counter()
samples = {}
for k in ctpl:
    v = get(k)
    try:
        j = json.loads(v)
    except Exception:
        print("parse fail", k); continue
    for sk, sv in (j.get("sections") or {}).items():
        t = sv.get("type")
        usage[t] += 1
        samples.setdefault(t, (k, sv.get("settings", {})))
print("\nsection types across collection templates:")
for t, n in usage.most_common():
    print("  %-42s %d" % (t, n))

tgt = "main-collection-product-grid"
if tgt in samples:
    k, s = samples[tgt]
    print("\nsample (%s) grid settings:" % k)
    for kk in sorted(s):
        if re.search(r"sale|label|badge|card|price|product", kk, re.I):
            print("   ", kk, "=", json.dumps(s[kk], ensure_ascii=False)[:80])
