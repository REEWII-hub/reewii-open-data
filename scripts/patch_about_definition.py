# -*- coding: utf-8 -*-
"""Patch /pages/about first sentence to a self-contained definition (GraphQL pageUpdate)."""
import io, json, urllib.parse, urllib.request

ENV = {}
for line in io.open(r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-seo\.env", encoding="utf-8-sig").read().splitlines():
    line = line.strip().lstrip("\ufeff")
    if "=" in line and not line.startswith("#"):
        k, v = line.split("=", 1)
        ENV[k.strip().strip('"').strip("'")] = v.strip().strip('"').strip("'")

SHOP, VER = ENV["SHOPIFY_SHOP"], ENV["SHOPIFY_API_VERSION"]
proxy = "http://127.0.0.1:7890"
op = urllib.request.build_opener(urllib.request.ProxyHandler({"http": proxy, "https": proxy}))

def req(method, url, payload=None, headers=None, form=False):
    data, hd = None, dict(headers or {})
    if payload is not None:
        if form:
            data = urllib.parse.urlencode(payload).encode()
            hd["Content-Type"] = "application/x-www-form-urlencoded"
        else:
            data = json.dumps(payload).encode()
            hd["Content-Type"] = "application/json"
    r = urllib.request.Request(url, data=data, method=method, headers=hd)
    with op.open(r, timeout=180) as resp:
        return resp.status, resp.read().decode()

st, body = req("POST", "https://%s/admin/oauth/access_token" % SHOP,
               {"client_id": ENV["SHOPIFY_CLIENT_ID"], "client_secret": ENV["SHOPIFY_CLIENT_SECRET"],
                "grant_type": "client_credentials"}, form=True)
H = {"X-Shopify-Access-Token": json.loads(body)["access_token"]}

st, b = req("GET", "https://%s/admin/api/%s/pages.json?handle=about&fields=id,handle,body_html" % (SHOP, VER), headers=H)
pg = json.loads(b)["pages"][0]
old = pg["body_html"]
OLD_S = "ReeWii is an online furniture and home decor store for every room in the house."
NEW_S = ("ReeWii is a US-based online furniture and home decor retailer for every room in the house, "
         "shipping nationwide from El Monte, California.")
assert OLD_S in old, "first sentence not found"
new = old.replace(OLD_S, NEW_S, 1)

q = """mutation PageUpdate($id: ID!, $page: PageUpdateInput!) {
  pageUpdate(id: $id, page: $page) {
    page { id handle title }
    userErrors { field message }
  }
}"""
gid = "gid://shopify/Page/%s" % pg["id"]
payload = {"query": q, "variables": {"id": gid, "page": {"body": new}}}
st, b = req("POST", "https://%s/admin/api/%s/graphql.json" % (SHOP, VER), payload, headers=H)
print(st, b[:600])
