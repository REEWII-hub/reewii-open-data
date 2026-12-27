# -*- coding: utf-8 -*-
import io, json, re, urllib.request, urllib.parse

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


Q = "query($h:String!){ collectionByHandle(handle:$h){ id title descriptionHtml seo{title} } }"
for h in ["holiday-light-storage", "office-storage-light"]:
    c = gql(Q, {"h": h})["data"]["collectionByHandle"]
    html = c["descriptionHtml"] or ""
    print("%-24s %-38s words=%-4d chars=%-5d template=%s" % (
        h, c["seo"]["title"][:38], len(re.sub(r"<[^>]+>", " ", html).split()), len(html),
        html.lower().startswith(("shop the", "discover", "browse", "bring home", "explore"))))
