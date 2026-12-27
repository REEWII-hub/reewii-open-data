# -*- coding: utf-8 -*-
"""查 MAIN 主题文件清单里是否有 llms.txt / robots.txt 等根级文件。"""
import io, json, os, urllib.parse, urllib.request

env = {}
for l in io.open(r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-seo\.env", encoding="utf-8-sig").read().splitlines():
    l = l.strip().lstrip("\ufeff")
    if "=" in l and not l.startswith("#"):
        k, v = l.split("=", 1)
        env[k.strip().strip('"').strip("'")] = v.strip().strip('"').strip("'")
SHOP, VER = env["SHOPIFY_SHOP"], env["SHOPIFY_API_VERSION"]
os.environ["HTTPS_PROXY"] = os.environ["HTTP_PROXY"] = "http://127.0.0.1:7890"
b = urllib.parse.urlencode({"grant_type": "client_credentials", "client_id": env["SHOPIFY_CLIENT_ID"],
                            "client_secret": env["SHOPIFY_CLIENT_SECRET"]}).encode()
TOK = json.loads(urllib.request.urlopen(urllib.request.Request(
    "https://%s/admin/oauth/access_token" % SHOP, data=b), timeout=40).read())["access_token"]
TH = env.get("SHOPIFY_THEME_ID", "gid://shopify/OnlineStoreTheme/192958988582")


def gql(q):
    p = json.dumps({"query": q}).encode()
    r = json.loads(urllib.request.urlopen(urllib.request.Request(
        "https://%s/admin/api/%s/graphql.json" % (SHOP, VER), data=p,
        headers={"X-Shopify-Access-Token": TOK, "Content-Type": "application/json"}), timeout=120).read())
    if "errors" in r:
        raise RuntimeError(json.dumps(r["errors"])[:300])
    return r["data"]


d = gql('{ theme(id: "%s") { name files(first: 250) { nodes { filename size } } } }' % TH)
fs = d["theme"]["files"]["nodes"]
print("theme:", d["theme"]["name"], "| files:", len(fs))
for f in sorted(fs, key=lambda x: x["filename"]):
    n = f["filename"].lower()
    if "llms" in n or "robots" in n or n.endswith(".txt") or "agents" in n:
        print("  ", f["filename"], f["size"])
