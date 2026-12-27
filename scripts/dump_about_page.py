# -*- coding: utf-8 -*-
"""Back up + patch the About page first sentence (brand entity definition)."""
import io, json, os, urllib.parse, urllib.request

ENV = {}
for line in io.open(r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-seo\.env", encoding="utf-8-sig").read().splitlines():
    line = line.strip().lstrip("\ufeff")
    if "=" in line and not line.startswith("#"):
        k, v = line.split("=", 1)
        ENV[k.strip().strip('"').strip("'")] = v.strip().strip('"').strip("'")

SHOP, VER = ENV["SHOPIFY_SHOP"], ENV["SHOPIFY_API_VERSION"]
proxy = "http://127.0.0.1:7890"
op = urllib.request.build_opener(urllib.request.ProxyHandler({"http": proxy, "https": proxy}))

def req(method, url, payload=None, headers=None, form=False):
    data, hd = None, dict(headers or {})
    if payload is not None:
        if form:
            data = urllib.parse.urlencode(payload).encode()
            hd["Content-Type"] = "application/x-www-form-urlencoded"
        else:
            data = json.dumps(payload).encode()
            hd["Content-Type"] = "application/json"
    r = urllib.request.Request(url, data=data, method=method, headers=hd)
    with op.open(r, timeout=180) as resp:
        return resp.status, resp.read().decode()

st, body = req("POST", "https://%s/admin/oauth/access_token" % SHOP,
               {"client_id": ENV["SHOPIFY_CLIENT_ID"], "client_secret": ENV["SHOPIFY_CLIENT_SECRET"],
                "grant_type": "client_credentials"}, form=True)
H = {"X-Shopify-Access-Token": json.loads(body)["access_token"]}

st, b = req("GET", "https://%s/admin/api/%s/pages.json?limit=250&fields=id,handle,title,body_html" % (SHOP, VER), headers=H)
pages = json.loads(b)["pages"]
pg = next((p for p in pages if p["handle"] == "about"), None)
if not pg:
    print("NO about page; handles:", [p["handle"] for p in pages])
    raise SystemExit(1)
print("id", pg["id"], "len", len(pg["body_html"]))
print("HEAD:", pg["body_html"][:400].replace("\n", " "))

bak = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data\dist\shopify-backup\page-about-before-brand.html.bak"
os.makedirs(os.path.dirname(bak), exist_ok=True)
io.open(bak, "w", encoding="utf-8").write(pg["body_html"])
print("backup ->", bak)
