# -*- coding: utf-8 -*-
"""在 3 个高流量集合描述里追加指向公寓净空表的自然句（含入链）"""
import io, json, os, urllib.request, urllib.parse

BASE = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data"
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
    r = json.loads(urllib.request.urlopen(req, timeout=90).read())
    if "errors" in r:
        raise RuntimeError(json.dumps(r["errors"])[:400])
    return r


LINK = "/pages/apartment-furniture-clearance-chart"
LINE = ('<p>Measuring first? The <a href="%s">apartment furniture clearance chart</a> '
        'gives walkway, door and sofa-to-coffee-table clearances for studio, 1-bed and 2-bed layouts, '
        'straight from our open clearance tables.</p>' % LINK)

HANDLES = ["sofas", "beds", "bedroom"]
Q = """query($q:String!){ collections(first:3, query:$q){ nodes{ id handle descriptionHtml } } }"""

os.makedirs(BASE + r"\dist\shopify-backup", exist_ok=True)
for h in HANDLES:
    nodes = gql(Q, {"q": "handle:" + h})["data"]["collections"]["nodes"]
    node = next((n for n in nodes if n["handle"] == h), None)
    if not node:
        print(h, "NOT FOUND"); continue
    d = node["descriptionHtml"] or ""
    if LINK in d:
        print(h, "already has link, skip"); continue
    bak = BASE + r"\dist\shopify-backup\collection-%s-desc.bak.html" % h
    if not os.path.exists(bak):
        io.open(bak, "w", encoding="utf-8").write(d)
    new = d.rstrip() + "\n" + LINE
    r = gql("""mutation($input:CollectionUpdateInput!){ collectionUpdate(collection:$input){
              collection{ handle } userErrors{ field message } } }""",
            {"input": {"id": node["id"], "descriptionHtml": new}})
    print(h, "userErrors:", r["data"]["collectionUpdate"]["userErrors"], "len", len(d), "->", len(new))
