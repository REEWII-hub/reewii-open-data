# -*- coding: utf-8 -*-
"""打印 cite 页里 v2.4.0 表格行的原始 HTML（含标签换行）。"""
import io
import json
import os
import re
import urllib.parse
import urllib.request

ROOT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-seo"
env = {}
for line in io.open(os.path.join(ROOT, ".env"), encoding="utf-8-sig"):
    line = line.strip()
    if line and not line.startswith("#") and "=" in line:
        k, v = line.split("=", 1)
        env[k.strip()] = v.strip()

SHOP, VER = env["SHOPIFY_SHOP"], env["SHOPIFY_API_VERSION"]
os.environ["HTTPS_PROXY"] = os.environ["HTTP_PROXY"] = "http://127.0.0.1:7890"


def tok(cid, sec):
    b = urllib.parse.urlencode({"grant_type": "client_credentials",
                                "client_id": cid, "client_secret": sec}).encode()
    return json.loads(urllib.request.urlopen(urllib.request.Request(
        "https://%s/admin/oauth/access_token" % SHOP, data=b), timeout=40).read())["access_token"]


H = {"X-Shopify-Access-Token": tok(env["SHOPIFY_CLIENT_ID"], env["SHOPIFY_CLIENT_SECRET"]),
     "Content-Type": "application/json"}
q = 'query{ page(id:"gid://shopify/Page/173672923430"){ body } }'
p = json.dumps({"query": q}).encode()
body = json.loads(urllib.request.urlopen(urllib.request.Request(
    "https://%s/admin/api/%s/graphql.json" % (SHOP, VER), data=p, headers=H), timeout=90).read())["data"]["page"]["body"]

i = body.find("v2.4.0</td>")
print(repr(body[max(0, i - 200):i + 400]))
print("---- count 25290889:", body.count("10.5281/zenodo.25290889"),
      "| 25448057:", body.count("10.5281/zenodo.25448057"))
