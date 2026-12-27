# -*- coding: utf-8 -*-
"""Probe: llms asset presence, h1 markup in open-data body, and the cite-page desc fix."""
import io, json, re, urllib.request, urllib.parse

BASE = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data"
env = dict(l.strip().split("=", 1) for l in
           io.open(r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-seo\.env",
                   encoding="utf-8-sig").read().splitlines()
           if "=" in l and not l.strip().startswith("#"))
SHOP = env["SHOPIFY_SHOP"].replace(".myshopify.com", "") + ".myshopify.com"
VER = env["SHOPIFY_API_VERSION"]
b = urllib.parse.urlencode({"grant_type": "client_credentials",
                            "client_id": env["SHOPIFY_CLIENT_ID"],
                            "client_secret": env["SHOPIFY_CLIENT_SECRET"]}).encode()
TOK = json.loads(urllib.request.urlopen(
    urllib.request.Request("https://%s/admin/oauth/access_token" % SHOP, data=b), timeout=30).read())["access_token"]


def gql(q, v=None):
    payload = json.dumps({"query": q, "variables": v or {}}).encode()
    req = urllib.request.Request("https://%s/admin/api/%s/graphql.json" % (SHOP, VER), data=payload,
                                 headers={"X-Shopify-Access-Token": TOK, "Content-Type": "application/json"})
    r = json.loads(urllib.request.urlopen(req, timeout=90).read())
    if "errors" in r:
        raise RuntimeError(json.dumps(r["errors"])[:400])
    return r


TQ = """query($id:ID!){ theme(id:$id){ files(first:20, filenames:["assets/llms.txt","assets/llms-full.txt","templates/llms.txt.liquid"]){ nodes{ filename size } } } }"""
print(gql(TQ, {"id": env["SHOPIFY_THEME_ID"]})["data"]["theme"]["files"]["nodes"])

PQ = """query($q:String!){ pages(first:3, query:$q){ nodes{ id handle body } } }"""
p = next(n for n in gql(PQ, {"q": "handle:open-data"})["data"]["pages"]["nodes"] if n["handle"] == "open-data")
body = p["body"]
i = body.find("<h1")
print("\nopen-data h1 area:\n", body[i:i + 600].replace("\n", " ")[:600])
print("\ncite link already present:", "cite-reewii-open-data" in body)
io.open(BASE + r"\dist\open_data_body_before_cite_link.html", "w", encoding="utf-8").write(body)
