# -*- coding: utf-8 -*-
import io, json, re, urllib.request, urllib.parse
env = dict(l.strip().split("=", 1) for l in
           io.open(r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-seo\.env",
                   encoding="utf-8-sig").read().splitlines() if "=" in l and not l.strip().startswith("#"))
SHOP = env["SHOPIFY_SHOP"].replace(".myshopify.com", "") + ".myshopify.com"
VER = env["SHOPIFY_API_VERSION"]
b = urllib.parse.urlencode({"grant_type": "client_credentials", "client_id": env["SHOPIFY_CLIENT_ID"],
                            "client_secret": env["SHOPIFY_CLIENT_SECRET"]}).encode()
TOK = json.loads(urllib.request.urlopen(urllib.request.Request(
    "https://%s/admin/oauth/access_token" % SHOP, data=b), timeout=30).read())["access_token"]


def gql(q, v=None):
    payload = json.dumps({"query": q, "variables": v or {}}).encode()
    req = urllib.request.Request("https://%s/admin/api/%s/graphql.json" % (SHOP, VER), data=payload,
                                 headers={"X-Shopify-Access-Token": TOK, "Content-Type": "application/json"})
    return json.loads(urllib.request.urlopen(req, timeout=90).read())


Q = """query($q:String!){ pages(first:3, query:$q){ nodes{ handle body } } }"""
for h in ("rug-sizes", "bar-stool-height"):
    node = next(n for n in gql(Q, {"q": "handle:" + h})["data"]["pages"]["nodes"] if n["handle"] == h)
    body = node["body"]
    i = body.find("rw-d-id")
    print("=" * 70, h)
    print(re.sub(r"\s+", " ", body[max(0, i - 500):i + 700]))
    j = body.find("Version history")
    if j > 0:
        print("\n[history section]", re.sub(r"\s+", " ", body[j:j + 900]))
