# -*- coding: utf-8 -*-
import io, json, urllib.request, urllib.parse

env = dict(l.strip().split("=", 1) for l in
           io.open(r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-seo\.env",
                   encoding="utf-8-sig").read().splitlines()
           if "=" in l and not l.strip().startswith("#"))
SHOP = env["SHOPIFY_SHOP"]; VER = env["SHOPIFY_API_VERSION"]
b = urllib.parse.urlencode({"grant_type": "client_credentials", "client_id": env["SHOPIFY_CLIENT_ID"],
                            "client_secret": env["SHOPIFY_CLIENT_SECRET"]}).encode()
TOK = json.loads(urllib.request.urlopen(
    urllib.request.Request("https://%s/admin/oauth/access_token" % SHOP, data=b), timeout=30).read())["access_token"]


def gql(q, v=None):
    payload = json.dumps({"query": q, "variables": v or {}}).encode()
    req = urllib.request.Request("https://%s/admin/api/%s/graphql.json" % (SHOP, VER), data=payload,
                                 headers={"X-Shopify-Access-Token": TOK, "Content-Type": "application/json"})
    return json.loads(urllib.request.urlopen(req, timeout=90).read())


q = """query{ __type(name:"Mutation"){ fields(includeDeprecated:true){ name args{ name type{ kind name ofType{ kind name ofType{ name } } } } } } }"""
r = gql(q)
for f in r["data"]["__type"]["fields"]:
    if f["name"].lower().startswith("collectionupdate"):
        print(f["name"])
        for a in f["args"]:
            t = a["type"]
            nm = t.get("name") or (t.get("ofType") or {}).get("name") or ((t.get("ofType") or {}).get("ofType") or {}).get("name")
            print("   ", a["name"], t["kind"], nm)
