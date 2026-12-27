# -*- coding: utf-8 -*-
"""List theme assets by size so we know which Liquid file renders the 863 KB header."""
import io, json, urllib.parse, urllib.request

ENV = {}
for line in io.open(r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-seo\.env", encoding="utf-8-sig").read().splitlines():
    line = line.strip().lstrip("\ufeff")
    if "=" in line and not line.startswith("#"):
        k, v = line.split("=", 1)
        ENV[k.strip().strip('"').strip("'")] = v.strip().strip('"').strip("'")

SHOP, VER = ENV["SHOPIFY_SHOP"], ENV["SHOPIFY_API_VERSION"]
TID = ENV["SHOPIFY_THEME_ID"].split("/")[-1]
data = urllib.parse.urlencode({"client_id": ENV["SHOPIFY_CLIENT_ID"], "client_secret": ENV["SHOPIFY_CLIENT_SECRET"],
                               "grant_type": "client_credentials"}).encode()
tok = json.loads(urllib.request.urlopen(urllib.request.Request(
    "https://%s/admin/oauth/access_token" % SHOP, data=data,
    headers={"Content-Type": "application/x-www-form-urlencoded"}), timeout=40).read())["access_token"]
H = {"X-Shopify-Access-Token": tok}

assets = []
url = "https://%s/admin/api/%s/themes/%s/assets.json?fields=key,size,content_type" % (SHOP, VER, TID)
while url:
    r = urllib.request.urlopen(urllib.request.Request(url, headers=H), timeout=60)
    d = json.loads(r.read())
    assets += d.get("assets", [])
    link = r.headers.get("Link") or ""
    url = None
    if 'rel="next"' in link:
        url = link.split("<")[1].split(">")[0]

liq = [a for a in assets if a["key"].endswith(".liquid")]
liq.sort(key=lambda a: -(a.get("size") or 0))
print("liquid assets:", len(liq))
for a in liq[:15]:
    print("  %8d  %s" % (a.get("size") or 0, a["key"]))
