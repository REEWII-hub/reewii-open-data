# -*- coding: utf-8 -*-
"""Add .neocities.org to the sameAs host allow-list in snippets/rw-org-sameas.liquid."""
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

KEY = "snippets/rw-org-sameas.liquid"
st, b = req("GET", f"https://{SHOP}/admin/api/{VER}/themes/{TID}/assets.json?asset%5Bkey%5D=" + urllib.parse.quote(KEY), headers=H)
old = json.loads(b)["asset"]["value"]

bak = os.path.join(ROOT, "dist", "shopify-backup", "rw-org-sameas.liquid.bak2")
open(bak, "w", encoding="utf-8", newline="").write(old)
print("backup", bak, len(old), "bytes")

if ".neocities.org" in old:
    print("already allows .neocities.org, nothing to do")
    raise SystemExit(0)

needle = "rw_v contains '.onrender.com'"
if needle not in old:
    print("PATTERN NOT FOUND - aborted")
    raise SystemExit(1)

new = old.replace(needle, needle + " or rw_v contains '.neocities.org'", 1)
assert len(new) == len(old) + len(" or rw_v contains '.neocities.org'")

st, r = req("PUT", f"https://{SHOP}/admin/api/{VER}/themes/{TID}/assets.json",
            {"asset": {"key": KEY, "value": new}}, headers=H)
print("put:", st)
if st == 200:
    print("updated_at", json.loads(r).get("asset", {}).get("updated_at"))
    for ln in json.loads(r).get("asset", {}).get("value", "").splitlines():
        if "neocities" in ln or "onrender" in ln:
            print(ln.strip()[:260])
else:
    print(r[:500])
