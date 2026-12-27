# -*- coding: utf-8 -*-
"""Is rw-answer-block actually rendered by the collection template?"""
import io, json, re, urllib.parse, urllib.request

env = {}
for l in io.open(r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-seo\.env", encoding="utf-8-sig").read().splitlines():
    l = l.strip().lstrip("\ufeff")
    if "=" in l and not l.startswith("#"):
        k, v = l.split("=", 1)
        env[k.strip().strip('"').strip("'")] = v.strip().strip('"').strip("'")
SHOP, VER = env["SHOPIFY_SHOP"], env["SHOPIFY_API_VERSION"]
TID = env["SHOPIFY_THEME_ID"].split("/")[-1]
b = urllib.parse.urlencode({"grant_type": "client_credentials", "client_id": env["SHOPIFY_CLIENT_ID"],
                            "client_secret": env["SHOPIFY_CLIENT_SECRET"]}).encode()
TOK = json.loads(urllib.request.urlopen(urllib.request.Request(
    "https://%s/admin/oauth/access_token" % SHOP, data=b), timeout=40).read())["access_token"]
H = {"X-Shopify-Access-Token": TOK}


def fetch(key):
    u = "https://%s/admin/api/%s/themes/%s/assets.json?asset[key]=%s" % (SHOP, VER, TID, urllib.parse.quote(key))
    return json.loads(urllib.request.urlopen(urllib.request.Request(u, headers=H), timeout=60).read())["asset"]["value"]


keys = []
url = "https://%s/admin/api/%s/themes/%s/assets.json?fields=key,size" % (SHOP, VER, TID)
while url:
    r = urllib.request.urlopen(urllib.request.Request(url, headers=H), timeout=60)
    keys += json.loads(r.read()).get("assets", [])
    link = r.headers.get("Link") or ""
    url = link.split("<")[1].split(">")[0] if 'rel="next"' in link else None

hits = []
for a in keys:
    k = a["key"]
    if not k.endswith(".liquid") or a.get("size", 0) < 500:
        continue
    if "collection" not in k and "layout" not in k:
        continue
    v = fetch(k)
    if "rw-answer-block" in v:
        hits.append((k, v.count("rw-answer-block")))
print("files rendering the snippet:", hits)
