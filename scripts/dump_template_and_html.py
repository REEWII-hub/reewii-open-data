# -*- coding: utf-8 -*-
"""Dump templates/collection.json locally and try to fetch the live collection HTML through the US proxy."""
import io, json, ssl, http.client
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
H = {"X-Shopify-Access-Token": tok}

C.request("GET", "/admin/api/%s/themes/%s/assets.json?asset[key]=templates/collection.json" % (API, THEME), headers=H)
r = C.getresponse()
val = json.loads(r.read().decode())["asset"]["value"]
io.open(ROOT + r"\reewii-open-data\dist\collection.json.now", "w", encoding="utf-8").write(val)
print("saved template, bytes:", len(val))

# live HTML fetch through the same US proxy
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) "
      "Chrome/131.0.0.0 Safari/537.36")
HH = {"User-Agent": UA, "Accept": "text/html,application/xhtml+xml", "Accept-Language": "en-US,en;q=0.9"}
try:
    C.request("GET", "/collections/boho-bedroom-furniture?view=probe", headers=HH)
    rr = C.getresponse(); html = rr.read().decode("utf-8", "replace")
    print("live status:", rr.status, "len:", len(html))
    for tag in ["PROBE_TAIL_OK", "rw-rel", "Related collections", "rw-related-next", "rw-tail-probe"]:
        print("  contains", tag, ":", tag in html)
    io.open(ROOT + r"\reewii-open-data\dist\live-collection.html", "w", encoding="utf-8").write(html)
except Exception as e:
    print("live fetch failed:", e)
