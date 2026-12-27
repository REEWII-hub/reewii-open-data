# -*- coding: utf-8 -*-
"""拉取线上 templates/agents.md.liquid，找数据页清单结构"""
import io, json, os, urllib.parse, urllib.request

ROOT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data"
ENV = {}
for line in io.open(r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-seo\.env", encoding="utf-8-sig").read().splitlines():
    line = line.strip().lstrip("\ufeff")
    if "=" in line and not line.startswith("#"):
        k, v = line.split("=", 1)
        ENV[k.strip().strip('"').strip("'")] = v.strip().strip('"').strip("'")
SHOP, VER, TID = ENV["SHOPIFY_SHOP"], ENV["SHOPIFY_API_VERSION"], ENV["SHOPIFY_THEME_ID"].split("/")[-1]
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
    with op.open(r, timeout=60) as resp:
        return resp.status, resp.read().decode()


st, body = req("POST", f"https://{SHOP}/admin/oauth/access_token",
               {"client_id": ENV["SHOPIFY_CLIENT_ID"], "client_secret": ENV["SHOPIFY_CLIENT_SECRET"],
                "grant_type": "client_credentials"}, form=True)
H = {"X-Shopify-Access-Token": json.loads(body)["access_token"]}

st, body = req("GET", f"https://{SHOP}/admin/api/{VER}/themes/{TID}/assets.json?asset[key]=templates/agents.md.liquid", headers=H)
val = json.loads(body)["asset"]["value"]
p = os.path.join(ROOT, "dist", "agents_live_2026-12-20.liquid")
io.open(p, "w", encoding="utf-8", newline="").write(val)
print("len", len(val), "->", p)
lines = val.splitlines()
print("lines", len(lines))
for i, l in enumerate(lines):
    if "pages/" in l or l.startswith("#") or "v2.3.0" in l:
        print(i, l[:150])
