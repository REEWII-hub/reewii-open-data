# -*- coding: utf-8 -*-
"""Download header.liquid and mobile-mega-menu.liquid, then profile the per-item markup."""
import io, json, os, re, urllib.parse, urllib.request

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

OUT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data\dist\theme"
os.makedirs(OUT, exist_ok=True)
for key in ("sections/header.liquid", "snippets/mobile-mega-menu.liquid"):
    u = "https://%s/admin/api/%s/themes/%s/assets.json?asset[key]=%s" % (SHOP, VER, TID, urllib.parse.quote(key))
    val = json.loads(urllib.request.urlopen(urllib.request.Request(u, headers=H), timeout=90).read())["asset"]["value"]
    p = os.path.join(OUT, key.replace("/", "__"))
    io.open(p, "w", encoding="utf-8", newline="").write(val)
    print(key, len(val), "->", p)
    print("   animationHover:", val.count("animationHover"), "| hover-rect:", val.count("hover-rect"),
          "| <li:", val.count("<li"), "| <svg:", val.count("<svg"))
