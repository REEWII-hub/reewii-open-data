# -*- coding: utf-8 -*-
"""读取 reewii.com /pages/open-data 的正文，检查是否含 RTD / GitBook 链接"""
import json, urllib.request, urllib.parse

ENV = {}
for line in open(r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-seo\.env", encoding="utf-8-sig").read().splitlines():
    line = line.strip().lstrip("\ufeff")
    if "=" in line and not line.startswith("#"):
        k, v = line.split("=", 1)
        ENV[k.strip().strip('"').strip("'")] = v.strip().strip('"').strip("'")

SHOP, VER = ENV["SHOPIFY_SHOP"], ENV["SHOPIFY_API_VERSION"]
proxy = "http://127.0.0.1:7890"
opener = urllib.request.build_opener(urllib.request.ProxyHandler({"http": proxy, "https": proxy}))


def req(method, url, payload=None, headers=None, form=False):
    data, hd = None, dict(headers or {})
    if payload is not None:
        if form:
            data = urllib.parse.urlencode(payload).encode()
            hd["Content-Type"] = "application/x-www-form-urlencoded"
        else:
            data = json.dumps(payload).encode()
            hd["Content-Type"] = "application/json"
    r = urllib.request.Request(url, data=data, method=method, headers=hd)
    with opener.open(r, timeout=60) as resp:
        return resp.status, resp.read().decode()


st, body = req("POST", f"https://{SHOP}/admin/oauth/access_token",
               {"client_id": ENV["SHOPIFY_CLIENT_ID"], "client_secret": ENV["SHOPIFY_CLIENT_SECRET"],
                "grant_type": "client_credentials"}, form=True)
H = {"X-Shopify-Access-Token": json.loads(body)["access_token"]}

st, body = req("GET", f"https://{SHOP}/admin/api/{VER}/pages/173418971430.json", headers=H)
page = json.loads(body)["page"]
html = page.get("body_html") or ""
print("title:", page.get("title"), "| published:", page.get("published_at"))
print("html bytes:", len(html.encode("utf-8")))
for kw in ["readthedocs", "gitbook", "netlify", "vercel", "pages.dev", "render.com", "github.io", "Mirror", "mirror", "Where else"]:
    print(f"  {kw}: {html.count(kw)}")

# 打印含 mirror 片段的结构
low = html.lower()
i = low.find("mirror")
print("--- excerpt around first 'mirror' ---")
print(html[max(0, i - 400): i + 1400] if i >= 0 else "no 'mirror' keyword")
