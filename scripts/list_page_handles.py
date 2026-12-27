# -*- coding: utf-8 -*-
import io, json, sys, urllib.parse, urllib.request

ROOT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data"
ENV = {}
for line in io.open(r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-seo\.env", encoding="utf-8-sig").read().splitlines():
    line = line.strip().lstrip("\ufeff")
    if "=" in line and not line.startswith("#"):
        k, v = line.split("=", 1)
        ENV[k.strip().strip('"').strip("'")] = v.strip().strip('"').strip("'")
proxy = "http://127.0.0.1:7890"
op = urllib.request.build_opener(urllib.request.ProxyHandler({"http": proxy, "https": proxy}))
d = urllib.parse.urlencode({"client_id": ENV["SHOPIFY_CLIENT_ID"], "client_secret": ENV["SHOPIFY_CLIENT_SECRET"],
                            "grant_type": "client_credentials"}).encode()
tok = json.loads(op.open(urllib.request.Request("https://%s/admin/oauth/access_token" % ENV["SHOPIFY_SHOP"], data=d), timeout=60).read())["access_token"]
H = {"X-Shopify-Access-Token": tok}
u = "https://%s/admin/api/%s/pages.json?limit=250&fields=id,handle,title" % (ENV["SHOPIFY_SHOP"], ENV["SHOPIFY_API_VERSION"])
r = op.open(urllib.request.Request(u, headers=H), timeout=60)
out = json.loads(r.read())["pages"]
print("total pages", len(out))
for x in out:
    if "clear" in x["handle"] or "circul" in x["handle"] or "clear" in x["title"].lower():
        print(x["id"], x["handle"], "|", x["title"][:60])
