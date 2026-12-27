# -*- coding: utf-8 -*-
"""列出主题里 llms/agents 相关文件，并导出两个待改文件到本地。"""
import io, json, os, urllib.parse, urllib.request

env = {}
for l in io.open(r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-seo\.env", encoding="utf-8-sig").read().splitlines():
    l = l.strip().lstrip("\ufeff")
    if "=" in l and not l.startswith("#"):
        k, v = l.split("=", 1)
        env[k.strip().strip('"').strip("'")] = v.strip().strip('"').strip("'")
SHOP, VER = env["SHOPIFY_SHOP"], env["SHOPIFY_API_VERSION"]
THEME = "192958988582"
os.environ["HTTPS_PROXY"] = os.environ["HTTP_PROXY"] = "http://127.0.0.1:7890"
b = urllib.parse.urlencode({"grant_type": "client_credentials", "client_id": env["SHOPIFY_THEME_CLIENT_ID"],
                            "client_secret": env["SHOPIFY_THEME_CLIENT_SECRET"]}).encode()
TOK = json.loads(urllib.request.urlopen(urllib.request.Request(
    "https://%s/admin/oauth/access_token" % SHOP, data=b), timeout=40).read())["access_token"]
BASE = "https://%s/admin/api/%s/themes/%s/assets" % (SHOP, VER, THEME)
H = {"X-Shopify-Access-Token": TOK, "Content-Type": "application/json"}
assets = json.loads(urllib.request.urlopen(urllib.request.Request(BASE + ".json", headers=H), timeout=60).read())["assets"]
keys = [a["key"] for a in assets]
print("llms/agents/txt files:")
for k in keys:
    if "llms" in k.lower() or "agents" in k.lower() or k.startswith("templates/robots"):
        print("  ", k)

OUT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data\dist\theme_dump"
os.makedirs(OUT, exist_ok=True)
for k in ["snippets/rw-sameas-sources.liquid", "templates/agents.md.liquid"]:
    v = json.loads(urllib.request.urlopen(urllib.request.Request(
        BASE + ".json?asset[key]=" + urllib.parse.quote(k), headers=H), timeout=60).read())["asset"]
    p = os.path.join(OUT, k.replace("/", "__"))
    io.open(p, "w", encoding="utf-8").write(v["value"])
    print("dumped", k, len(v["value"]), "->", p)
