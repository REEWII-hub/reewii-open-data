# -*- coding: utf-8 -*-
"""把 header.liquid 里 rw_org_social 的 GitBook 链接从 /open-data 换成站根（无尾斜杠）"""
import json, os, urllib.request, urllib.parse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ENV = {}
for line in open(r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-seo\.env", encoding="utf-8-sig").read().splitlines():
    line = line.strip().lstrip("\ufeff")
    if "=" in line and not line.startswith("#"):
        k, v = line.split("=", 1)
        ENV[k.strip().strip('"').strip("'")] = v.strip().strip('"').strip("'")

SHOP, VER = ENV["SHOPIFY_SHOP"], ENV["SHOPIFY_API_VERSION"]
TID = ENV["SHOPIFY_THEME_ID"].split("/")[-1]
proxy = "http://127.0.0.1:7890"
opener = urllib.request.build_opener(urllib.request.ProxyHandler({"http": proxy, "https": proxy}))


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
    with opener.open(r, timeout=60) as resp:
        return resp.status, resp.read().decode()


st, body = req("POST", f"https://{SHOP}/admin/oauth/access_token",
               {"client_id": ENV["SHOPIFY_CLIENT_ID"], "client_secret": ENV["SHOPIFY_CLIENT_SECRET"],
                "grant_type": "client_credentials"}, form=True)
H = {"X-Shopify-Access-Token": json.loads(body)["access_token"]}

st, body = req("GET", f"https://{SHOP}/admin/api/{VER}/themes/{TID}/assets.json?asset[key]=sections%2Fheader.liquid", headers=H)
val = json.loads(body)["asset"]["value"]

OLD = "https://reewii.gitbook.io/reewii-docs/open-data"
NEW = "https://reewii.gitbook.io/reewii-docs"

print("old present:", OLD in val, "| new already present:", NEW + "|" in val)
if OLD not in val:
    print("nothing to replace")
else:
    bak = os.path.join(ROOT, "dist", "shopify-backup", "header.liquid.bak3")
    os.makedirs(os.path.dirname(bak), exist_ok=True)
    open(bak, "w", encoding="utf-8", newline="").write(val)
    new_val = val.replace(OLD, NEW)
    st, r = req("PUT", f"https://{SHOP}/admin/api/{VER}/themes/{TID}/assets.json",
                {"asset": {"key": "sections/header.liquid", "value": new_val}}, headers=H)
    print("put:", st, json.loads(r).get("asset", {}).get("updated_at") if st == 200 else r[:300])
    print("backup:", bak, os.path.getsize(bak))
