# -*- coding: utf-8 -*-
"""Probe: can we unpublish a collection without write_publications? (introspect CollectionUpdateInput)"""
import io, json, urllib.request, urllib.parse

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
    return json.loads(urllib.request.urlopen(req, timeout=60).read())


for t in ["CollectionUpdateInput", "CollectionInput"]:
    r = gql('{ __type(name:"%s"){ inputFields{ name type{ name kind ofType{ name } } } } }' % t)
    tp = (r.get("data") or {}).get("__type")
    print("==", t, "->", "not found" if not tp else "")
    if tp:
        print("   ", ", ".join(f["name"] for f in tp["inputFields"]))

r = gql('{ currentAppInstallation{ accessScopes{ handle } } }')
sc = (r.get("data") or {}).get("currentAppInstallation")
print("\ncurrent scopes:", ", ".join(s["handle"] for s in sc["accessScopes"]) if sc else r.get("errors"))
