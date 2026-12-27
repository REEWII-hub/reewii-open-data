# -*- coding: utf-8 -*-
"""查 /llms.txt 在店内的来源：redirect、page、或主题模板。"""
import io, json, urllib.parse, urllib.request

env = {}
for l in io.open(r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-seo\.env", encoding="utf-8-sig").read().splitlines():
    l = l.strip().lstrip("\ufeff")
    if "=" in l and not l.startswith("#"):
        k, v = l.split("=", 1)
        env[k.strip().strip('"').strip("'")] = v.strip().strip('"').strip("'")
SHOP, VER = env["SHOPIFY_SHOP"], env["SHOPIFY_API_VERSION"]
b = urllib.parse.urlencode({"grant_type": "client_credentials", "client_id": env["SHOPIFY_CLIENT_ID"],
                            "client_secret": env["SHOPIFY_CLIENT_SECRET"]}).encode()
TOK = json.loads(urllib.request.urlopen(urllib.request.Request(
    "https://%s/admin/oauth/access_token" % SHOP, data=b), timeout=40).read())["access_token"]
RH = {"X-Shopify-Access-Token": TOK, "Content-Type": "application/json"}
API = "https://%s/admin/api/%s" % (SHOP, VER)


def get(path):
    return json.loads(urllib.request.urlopen(urllib.request.Request(API + path, headers=RH), timeout=120).read())


try:
    red = get("/redirects.json?path=%2Fllms.txt&limit=5")
    print("redirects:", json.dumps(red)[:400])
except Exception as e:
    print("redirects err:", e)

for q in ("llms", "llms-txt"):
    try:
        pg = get("/pages.json?limit=5&title=%s" % urllib.parse.quote(q))
        print("pages(%s):" % q, [(p["id"], p["handle"], len(p.get("body_html") or "")) for p in pg.get("pages", [])])
    except Exception as e:
        print("pages err", e)

# 主题里所有 json/liquid 模板里含 llms 的
themes = get("/themes.json")["themes"]
live = [t for t in themes if t["role"] == "main"]
print("main theme:", [(t["id"], t["name"]) for t in live])
assets = get("/themes/%d/assets.json" % live[0]["id"])["assets"]
print("total assets", len(assets))
print("suspicious:", [a["key"] for a in assets if "robot" in a["key"] or "llm" in a["key"] or "agents" in a["key"]])
