# -*- coding: utf-8 -*-
"""Push the three brand-entity assets to the live theme."""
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
    with op.open(r, timeout=180) as resp:
        return resp.status, resp.read().decode()

st, body = req("POST", "https://%s/admin/oauth/access_token" % SHOP,
               {"client_id": ENV["SHOPIFY_CLIENT_ID"], "client_secret": ENV["SHOPIFY_CLIENT_SECRET"],
                "grant_type": "client_credentials"}, form=True)
H = {"X-Shopify-Access-Token": json.loads(body)["access_token"]}

base = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data\dist\current"
pairs = [
    ("sections__header.liquid", "sections/header.liquid"),
    ("snippets__rw-home-schema.liquid", "snippets/rw-home-schema.liquid"),
    ("templates__agents.md.liquid", "templates/agents.md.liquid"),
]
for fn, key in pairs:
    src = io.open(os.path.join(base, fn), encoding="utf-8").read()
    st, b = req("PUT", "https://%s/admin/api/%s/themes/%s/assets.json" % (SHOP, VER, TID),
                {"asset": {"key": key, "value": src}}, headers=H)
    ok = '"key"' in b
    print(st, "OK" if ok else "FAIL", key, len(src), b[:120].replace("\n", " "))
