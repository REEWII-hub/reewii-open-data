# -*- coding: utf-8 -*-
"""Download every theme asset (liquid/json/js/css) and grep for the screenshot prices."""
import http.client, io, json, os, re, ssl, time

ROOT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat"
OUT = os.path.join(ROOT, "reewii-open-data", "dist", "theme_all")
os.makedirs(OUT, exist_ok=True)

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


def get(path):
    C.request("GET", path, headers=H)
    return json.loads(C.getresponse().read().decode())


assets = []
cur = None
for _ in range(10):
    p = "/admin/api/%s/themes/%s/assets.json?limit=250" % (API, THEME)
    if cur:
        p += "&page_info=" + cur
    C.request("GET", p, headers=H)
    resp = C.getresponse()
    link = resp.headers.get("Link", "")
    d = json.loads(resp.read().decode())
    assets += [a["key"] for a in d.get("assets", [])]
    m = re.search(r'page_info=([^&>]+)>; rel="next"', link)
    if not m:
        break
    cur = m.group(1)

text_assets = [k for k in assets if k.endswith((".liquid", ".json", ".js", ".css")) and not k.startswith("assets/")]
print("assets total:", len(assets), "| text to fetch:", len(text_assets))

for i, key in enumerate(text_assets):
    path = os.path.join(OUT, key.replace("/", "__"))
    if os.path.exists(path) and os.path.getsize(path) > 0:
        continue
    try:
        C.request("GET", "/admin/api/%s/themes/%s/assets.json?asset[key]=%s" % (API, THEME, key), headers=H)
        r = json.loads(C.getresponse().read().decode())
        val = (r.get("asset") or {}).get("value")
        if val is not None:
            io.open(path, "w", encoding="utf-8", newline="\n").write(val)
    except Exception as e:
        print("skip", key, e)
    if i % 50 == 0:
        print("  fetched", i, key)
print("done ->", OUT)
