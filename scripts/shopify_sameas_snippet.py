import json, os, urllib.request, urllib.parse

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

for key in ["snippets/rw-org-sameas.liquid"]:
    st, body = req("GET", f"https://{SHOP}/admin/api/{VER}/themes/{TID}/assets.json?asset[key]={urllib.parse.quote(key)}", headers=H)
    if st != 200:
        print(key, st, body[:200]); continue
    val = json.loads(body)["asset"]["value"]
    print(f"===== {key} ({len(val)} chars) =====")
    print(val[:2500])
