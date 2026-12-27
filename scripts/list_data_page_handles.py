# -*- coding: utf-8 -*-
import io, json, urllib.parse, urllib.request
env = {}
for l in io.open(r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-seo\.env", encoding="utf-8-sig").read().splitlines():
    l = l.strip().lstrip("\ufeff")
    if "=" in l and not l.startswith("#"):
        k, v = l.split("=", 1)
        env[k.strip().strip('"').strip("'")] = v.strip().strip('"').strip("'")
SHOP, VER = env["SHOPIFY_SHOP"], env["SHOPIFY_API_VERSION"]
b = urllib.parse.urlencode({"grant_type": "client_credentials", "client_id": env["SHOPIFY_CLIENT_ID"],
                            "client_secret": env["SHOPIFY_CLIENT_SECRET"]}).encode()
TOK = json.loads(urllib.request.urlopen(urllib.request.Request(
    "https://%s/admin/oauth/access_token" % SHOP, data=b), timeout=40).read())["access_token"]

def gql(q):
    p = json.dumps({"query": q}).encode()
    return json.loads(urllib.request.urlopen(urllib.request.Request(
        "https://%s/admin/api/%s/graphql.json" % (SHOP, VER), data=p,
        headers={"X-Shopify-Access-Token": TOK, "Content-Type": "application/json"}), timeout=90).read())["data"]

hs, after = [], None
while True:
    q = '{ pages(first: 100%s) { pageInfo { hasNextPage endCursor } nodes { handle title } } }' % (
        '' if after is None else ', after: "%s"' % after)
    d = gql(q)["pages"]
    hs += [(n["handle"], n["title"]) for n in d["nodes"]]
    if not d["pageInfo"]["hasNextPage"]:
        break
    after = d["pageInfo"]["endCursor"]
kw = ["mattress", "sofa", "dining", "kitchen", "bar-stool", "tv", "rug", "desk", "closet", "nightstand",
      "dresser", "clearance", "size", "dimension", "apa", "-sizes"]
for h, t in sorted(hs):
    if any(k in h for k in kw):
        print(h, "|", t[:56])
print("TOTAL", len(hs))
