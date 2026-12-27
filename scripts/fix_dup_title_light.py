# -*- coding: utf-8 -*-
"""Resolve the duplicate title created by the office-storage-light rename."""
import io, json, urllib.request, urllib.parse

BASE = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data"
env = dict(l.strip().split("=", 1) for l in
           io.open(r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-seo\.env",
                   encoding="utf-8-sig").read().splitlines()
           if "=" in l and not l.strip().startswith("#"))
SHOP = env["SHOPIFY_SHOP"].replace(".myshopify.com", "") + ".myshopify.com"
VER = env["SHOPIFY_API_VERSION"]
body = urllib.parse.urlencode({"grant_type": "client_credentials",
                               "client_id": env["SHOPIFY_CLIENT_ID"],
                               "client_secret": env["SHOPIFY_CLIENT_SECRET"]}).encode()
TOK = json.loads(urllib.request.urlopen(
    urllib.request.Request("https://%s/admin/oauth/access_token" % SHOP, data=body), timeout=30).read())["access_token"]


def gql(q, v=None):
    payload = json.dumps({"query": q, "variables": v or {}}).encode()
    req = urllib.request.Request("https://%s/admin/api/%s/graphql.json" % (SHOP, VER), data=payload,
                                 headers={"X-Shopify-Access-Token": TOK, "Content-Type": "application/json"})
    r = json.loads(urllib.request.urlopen(req, timeout=60).read())
    if "errors" in r:
        raise RuntimeError(json.dumps(r["errors"])[:300])
    return r


Q = """query($h:String!,$n:Int!){ collectionByHandle(handle:$h){ id title seo{title}
 products(first:$n){ edges{ node{ id } } } } }"""
A = gql(Q, {"h": "holiday-light-storage", "n": 250})["data"]["collectionByHandle"]
B = gql(Q, {"h": "office-storage-light", "n": 250})["data"]["collectionByHandle"]
ia = {e["node"]["id"] for e in A["products"]["edges"]}
ib = {e["node"]["id"] for e in B["products"]["edges"]}
print("holiday-light-storage(%d) vs office-storage-light(%d) overlap %d" % (len(ia), len(ib), len(ia & ib)))
print("titles:", A["title"], "|", B["title"])

NEW = "Light Clips & Cord Organizers | ReeWii"
MF = """mutation($m:[MetafieldsSetInput!]!){ metafieldsSet(metafields:$m){ metafields{key value} userErrors{field message} } }"""
r = gql(MF, {"m": [{"ownerId": B["id"], "namespace": "global", "key": "title_tag",
                    "type": "single_line_text_field", "value": NEW}]})
print("write:", r["data"]["metafieldsSet"]["userErrors"] or "OK")
print("readback:", gql(Q, {"h": "office-storage-light", "n": 1})["data"]["collectionByHandle"]["seo"]["title"])
