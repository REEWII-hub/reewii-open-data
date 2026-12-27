# -*- coding: utf-8 -*-
"""公共 Shopify Admin GraphQL 助手（供本目录脚本 import）。"""
import io
import json
import os
import urllib.parse
import urllib.request

ENV_PATH = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-seo\.env"


def load_env():
    env = {}
    for line in io.open(ENV_PATH, encoding="utf-8-sig"):
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            env[k.strip()] = v.strip()
    return env


ENV = load_env()
SHOP, VER = ENV["SHOPIFY_SHOP"], ENV["SHOPIFY_API_VERSION"]
os.environ.setdefault("HTTPS_PROXY", "http://127.0.0.1:7890")
os.environ.setdefault("HTTP_PROXY", "http://127.0.0.1:7890")


def token(cid, sec):
    b = urllib.parse.urlencode({"grant_type": "client_credentials",
                                "client_id": cid, "client_secret": sec}).encode()
    return json.loads(urllib.request.urlopen(urllib.request.Request(
        "https://%s/admin/oauth/access_token" % SHOP, data=b), timeout=40).read())["access_token"]


H_API = {"X-Shopify-Access-Token": token(ENV["SHOPIFY_CLIENT_ID"], ENV["SHOPIFY_CLIENT_SECRET"]),
         "Content-Type": "application/json"}


def gql(q, v=None, raw=False):
    p = json.dumps({"query": q, "variables": v or {}}).encode()
    r = json.loads(urllib.request.urlopen(urllib.request.Request(
        "https://%s/admin/api/%s/graphql.json" % (SHOP, VER), data=p, headers=H_API),
        timeout=120).read())
    if raw:
        return r
    if "errors" in r:
        raise RuntimeError(json.dumps(r["errors"])[:500])
    return r["data"]
