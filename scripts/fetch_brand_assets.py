# -*- coding: utf-8 -*-
"""Fetch selected theme assets from the live theme into dist/current/."""
import io, json, os, urllib.parse, urllib.request

ENV = {}
for line in io.open(r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-seo\.env", encoding="utf-8-sig").read().splitlines():
    line = line.strip().lstrip("\ufeff")
    if "=" in line and not line.startswith("#"):
        k, v = line.split("=", 1)
        ENV[k.strip().strip('"').strip("'")] = v.strip().strip('"').strip("'")

SHOP, VER = ENV["SHOPIFY_SHOP"], ENV["SHOPIFY_API_VERSION"]
TID = ENV["SHOPIFY_THEME_ID"].split("/")[-1]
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
    with op.open(r, timeout=120) as resp:
        return resp.status, resp.read().decode()

st, body = req("POST", "https://%s/admin/oauth/access_token" % SHOP,
               {"client_id": ENV["SHOPIFY_CLIENT_ID"], "client_secret": ENV["SHOPIFY_CLIENT_SECRET"],
                "grant_type": "client_credentials"}, form=True)
H = {"X-Shopify-Access-Token": json.loads(body)["access_token"]}

KEYS = ["sections/header.liquid", "snippets/rw-home-schema.liquid", "templates/agents.md.liquid"]
outdir = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data\dist\current"
os.makedirs(outdir, exist_ok=True)
for key in KEYS:
    st, b = req("GET", "https://%s/admin/api/%s/themes/%s/assets.json?asset%%5Bkey%%5D=%s"
                % (SHOP, VER, TID, urllib.parse.quote(key)), headers=H)
    v = json.loads(b).get("asset", {}).get("value", "")
    name = key.replace("/", "__")
    with io.open(os.path.join(outdir, name), "w", encoding="utf-8") as f:
        f.write(v)
    print("OK", key, len(v), "->", name)
