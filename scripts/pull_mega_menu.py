# -*- coding: utf-8 -*-
"""Fetch snippets/mega-menu.liquid and profile one loop iteration."""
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
key = "snippets/mega-menu.liquid"
u = "https://%s/admin/api/%s/themes/%s/assets.json?asset[key]=%s" % (SHOP, VER, TID, urllib.parse.quote(key))
v = json.loads(urllib.request.urlopen(urllib.request.Request(u, headers=H), timeout=90).read())["asset"]["value"]
p = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data\dist\theme\snippets__mega-menu.liquid"
io.open(p, "w", encoding="utf-8", newline="").write(v)
print("chars", len(v))
print("animationHover", v.count("animationHover"), "| hover-rect", v.count("hover-rect"),
      "| <li", v.count("<li"), "| {% for", v.count("{% for"), "| {% render", v.count("{% render"))
print("\n--- li block sample ---")
i = v.find("animationHover")
print(v[max(0, i - 1200): i + 1500])
