# -*- coding: utf-8 -*-
"""Which product-grid snippets render price WITHOUT compare-at / promo badges?"""
import http.client, io, json, ssl, re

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

def get(k):
    C.request("GET", "/admin/api/%s/themes/%s/assets.json?asset[key]=%s" % (API, THEME, k), headers=H)
    r = C.getresponse(); body = r.read()
    if r.status != 200: return None
    return json.loads(body.decode())["asset"].get("value") or ""

# 找出所有输出 money 价格、但没有 compare_at 的 liquid（即不自带划线价的地方）
cand = [k for k in keys if k.endswith(".liquid")]
print("liquid assets:", len(cand))
nocmp, withcmp = [], []
for k in cand:
    v = get(k)
    if v is None: continue
    if re.search(r"\|\s*money", v):
        if "compare_at" in v:
            withcmp.append(k)
        else:
            nocmp.append(k)
print("\n有 money 但完全没有 compare_at 的文件（%d）:" % len(nocmp))
for k in nocmp: print("   ", k)
print("\n有 compare_at 的文件（%d）:" % len(withcmp))
for k in withcmp: print("   ", k)
