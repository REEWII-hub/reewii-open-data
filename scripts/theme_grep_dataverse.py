# -*- coding: utf-8 -*-
"""在 MAIN 主题所有 liquid/json 文件里搜 dataverse 引用。用法：python theme_grep_dataverse.py"""
import io, json, os, time, urllib.parse, urllib.request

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


def get(path):
    return json.loads(urllib.request.urlopen(urllib.request.Request(
        BASE + ".json?asset[key]=" + urllib.parse.quote(path), headers=H), timeout=60).read())


assets = json.loads(urllib.request.urlopen(urllib.request.Request(BASE + ".json", headers=H), timeout=60).read())["assets"]
keys = [a["key"] for a in assets]
print("theme assets:", len(keys))
cand = [k for k in keys if k.endswith((".liquid", ".json", ".txt")) and not k.startswith("assets/")]
print("scanning:", len(cand))
hits = []
for i, k in enumerate(cand, 1):
    try:
        v = get(k)["asset"].get("value") or ""
    except Exception as ex:
        print("  ERR", k, ex)
        continue
    if "dataverse" in v.lower():
        idx = v.lower().find("dataverse")
        hits.append(k)
        print("HIT %-46s  ...%s..." % (k, v[max(0, idx - 90):idx + 90].replace("\n", " ")))
    if i % 30 == 0:
        print("  ..%d/%d" % (i, len(cand)), flush=True)
    time.sleep(0.15)
print("hits:", hits)
