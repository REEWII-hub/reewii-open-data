# -*- coding: utf-8 -*-
"""office-storage-light is a 56/57 subset of holiday-light-storage -> revert its body,
avoiding a second copy of the same page while the 301 decision is pending."""
import io, json, re, urllib.request, urllib.parse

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


snap = {r["handle"]: r for r in json.load(io.open(BASE + r"\dist\template_bodies.json", encoding="utf-8"))}
old = snap["office-storage-light"]["body"]
print("old template body words:", len(re.sub(r"<[^>]+>", " ", old).split()))

Q = "query($h:String!){ collectionByHandle(handle:$h){ id title descriptionHtml } }"
UPD = """mutation($input:CollectionInput!){ collectionUpdate(input:$input){
  collection{ descriptionHtml } userErrors{field message} } }"""

for h, html in [("office-storage-light", old)]:
    c = gql(Q, {"h": h})["data"]["collectionByHandle"]
    r = gql(UPD, {"input": {"id": c["id"], "descriptionHtml": html}})
    ue = r["data"]["collectionUpdate"]["userErrors"]
    got = (r["data"]["collectionUpdate"]["collection"] or {}).get("descriptionHtml", "")
    print(h, "reverted:", "OK" if not ue and got.strip() == html.strip() else ("FAIL " + json.dumps(ue)[:100]))

for h in ["holiday-light-storage"]:
    c = gql(Q, {"h": h})["data"]["collectionByHandle"]
    t = c["descriptionHtml"] or ""
    print("%s body: %d chars, %d words, template=%s" % (
        h, len(t), len(re.sub(r"<[^>]+>", " ", t).split()),
        t.lower().startswith(("shop the", "discover", "browse", "bring home", "explore"))))
