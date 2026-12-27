# -*- coding: utf-8 -*-
"""llms.txt 的 How to cite 段还停在 v1.0.0，统一到 v2.2.0（用行定位，避免引号字符差异）"""
import io, json, urllib.parse, urllib.request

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
    with op.open(r, timeout=90) as resp:
        return resp.status, resp.read().decode()


st, body = req("POST", f"https://{SHOP}/admin/oauth/access_token",
               {"client_id": ENV["SHOPIFY_CLIENT_ID"], "client_secret": ENV["SHOPIFY_CLIENT_SECRET"],
                "grant_type": "client_credentials"}, form=True)
H = {"X-Shopify-Access-Token": json.loads(body)["access_token"]}
KEY = "templates/agents.md.liquid"
st, body = req("GET", f"https://{SHOP}/admin/api/{VER}/themes/{TID}/assets.json?asset[key]={KEY}", headers=H)
val = json.loads(body)["asset"]["value"]

if "These are the current release strings." in val:
    print("already aligned")
    raise SystemExit(0)

lines = val.split("\n")
target = None
for i, l in enumerate(lines):
    if "Mattress Size" in l and l.startswith(">"):
        target = i
        break
assert target is not None, "cite line not found"
lines.insert(target, "These are the current release strings. Older versions stay citable through their version DOI, and the concept DOI always resolves to the newest release.\n")
val2 = "\n".join(lines)
before = val2.count("v1.0.0 (2026-12-15)")
val2 = val2.replace("v1.0.0 (2026-12-15)", "v2.2.0 (2026-12-20)")
print("cite lines updated:", before, "len", len(val), "->", len(val2))
st, body = req("PUT", f"https://{SHOP}/admin/api/{VER}/themes/{TID}/assets.json",
               {"asset": {"key": KEY, "value": val2}}, H)
print("PUT", st)
io.open(ROOT + r"\dist\agents_after_cite_align.liquid", "w", encoding="utf-8", newline="").write(val2)
