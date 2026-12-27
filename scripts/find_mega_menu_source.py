# -*- coding: utf-8 -*-
"""Find the snippet(s) that render the desktop mega menu."""
import io, json, re, urllib.parse, urllib.request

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

keys, url = [], "https://%s/admin/api/%s/themes/%s/assets.json?fields=key,size,content_type" % (SHOP, VER, TID)
while url:
    r = urllib.request.urlopen(urllib.request.Request(url, headers=H), timeout=60)
    keys += json.loads(r.read()).get("assets", [])
    link = r.headers.get("Link") or ""
    url = link.split("<")[1].split(">")[0] if 'rel="next"' in link else None

def fetch(key):
    u = "https://%s/admin/api/%s/themes/%s/assets.json?asset[key]=%s" % (SHOP, VER, TID, urllib.parse.quote(key))
    return json.loads(urllib.request.urlopen(urllib.request.Request(u, headers=H), timeout=90).read())["asset"]["value"]

cands = [a["key"] for a in keys if a["key"].endswith(".liquid") and a.get("size", 0) > 2000]
print("scanning", len(cands), "liquid files for marker strings")
for k in cands:
    try:
        v = fetch(k)
    except Exception as e:
        print("ERR", k, e)
        continue
    hits = [m for m in ("tabbed-mega-menu-list", "animationHover", "mega-menu__item", "hover-rect") if m in v]
    if hits:
        print("  %-52s %8d %s" % (k, len(v), hits))
