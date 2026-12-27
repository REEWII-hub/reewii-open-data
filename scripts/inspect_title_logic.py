#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Inspect how the live theme builds <title>, to decide whether page.seo/metafields
can override it or page.title must be edited."""
import json
import os
import re
import ssl
import urllib.parse
import urllib.request

ENV = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-seo\.env"
PROXY = "http://127.0.0.1:7890"


def load_env(path):
    d = {}
    with open(path, encoding="utf-8-sig") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, v = line.split("=", 1)
            d[k.strip()] = v.strip()
    return d


def opener():
    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE
    h = urllib.request.ProxyHandler({"http": PROXY, "https": PROXY})
    return urllib.request.build_opener(h, urllib.request.HTTPSHandler(context=ctx))


env = load_env(ENV)
shop, ver = env["SHOPIFY_SHOP"], env["SHOPIFY_API_VERSION"]
theme = env["SHOPIFY_THEME_ID"]
op = opener()

body = urllib.parse.urlencode({
    "grant_type": "client_credentials",
    "client_id": env["SHOPIFY_CLIENT_ID"],
    "client_secret": env["SHOPIFY_CLIENT_SECRET"],
}).encode()
req = urllib.request.Request("https://%s/admin/oauth/access_token" % shop, data=body,
                             headers={"Content-Type": "application/x-www-form-urlencoded"})
tok = json.loads(op.open(req, timeout=60).read())["access_token"]


def asset(key):
    url = "https://%s/admin/api/%s/themes/%s/assets.json?asset[key]=%s" % (
        shop, ver, theme, urllib.parse.quote(key))
    r = urllib.request.Request(url, headers={"X-Shopify-Access-Token": tok})
    try:
        return json.loads(op.open(r, timeout=60).read())["asset"].get("value", "")
    except Exception as e:
        return "ERR:%s" % e


def themes():
    url = "https://%s/admin/api/%s/themes.json" % (shop, ver)
    r = urllib.request.Request(url, headers={"X-Shopify-Access-Token": tok})
    try:
        data = json.loads(op.open(r, timeout=60).read())
        return [(t["id"], t.get("name"), t.get("role")) for t in data.get("themes", [])]
    except Exception as e:
        return "ERR:%s" % e


tl = themes()
print("themes:", tl)
if isinstance(tl, list):
    main = [t for t in tl if t[2] == "main"]
    if main:
        theme = main[0][0]
        print("using theme:", theme)

for key in ("layout/theme.liquid",):
    src = asset(key)
    print("=" * 70)
    print(key, "bytes:", len(src))
    lines = src.split("\n")
    for i in range(118, min(152, len(lines))):
        print("  %4d: %s" % (i + 1, lines[i][:170]))
