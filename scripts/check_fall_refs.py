# -*- coding: utf-8 -*-
"""Check whether any menu (or the shop-by-* pages) references shop-fall-decor before merging it away."""
import http.client, io, json, ssl
ROOT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat"
env = {}
for l in io.open(ROOT + r"\reewii-seo\.env", encoding="utf-8-sig").read().splitlines():
    if "=" in l:
        k, v = l.split("=", 1); env[k.strip()] = v.strip().strip('"')
SHOP = env["SHOPIFY_SHOP"].replace(".myshopify.com", "") + ".myshopify.com"
API = env["SHOPIFY_API_VERSION"]
CTX = ssl.create_default_context(); CTX.check_hostname = False; CTX.verify_mode = ssl.CERT_NONE
import rwsock; C = rwsock.connect(SHOP, CTX)
b = ("grant_type=client_credentials&client_id=%s&client_secret=%s"
     % (env["SHOPIFY_CLIENT_ID"], env["SHOPIFY_CLIENT_SECRET"])).encode()
C.request("POST", "/admin/oauth/access_token", body=b,
          headers={"Content-Type": "application/x-www-form-urlencoded"})
tok = json.loads(C.getresponse().read().decode())["access_token"]
H = {"X-Shopify-Access-Token": tok, "Content-Type": "application/json"}


def gql(q, v=None):
    C.request("POST", "/admin/api/%s/graphql.json" % API,
              body=json.dumps({"query": q, "variables": v or {}}).encode(), headers=H)
    d = json.loads(C.getresponse().read().decode())
    if "errors" in d:
        print("ERR", json.dumps(d["errors"])[:300])
    return d.get("data") or {}


Q = """query{ menus(first:30){ edges{ node{ handle title
  items{ title url type resourceId
    items{ title url type resourceId items{ title url type resourceId } } } } } } }"""
d = gql(Q)
hits = []


def walk(items, menu, path):
    for it in items or []:
        p = path + " > " + (it["title"] or "")
        if "shop-fall-decor" in (it.get("url") or "") or "shop-fall-decor" in json.dumps(it):
            hits.append("%s | %s | %s" % (menu, p, it.get("url")))
        walk(it.get("items"), menu, p)


for e in d["menus"]["edges"]:
    n = e["node"]
    walk(n["items"], n["handle"], "")
print("su menus:", len(d["menus"]["edges"]))
print("hits:", len(hits))
for h in hits:
    print("  ", h)

# also check pages referencing it
P = """query{ pages(first:100){ edges{ node{ handle title body } } } }"""
d2 = gql(P)
ph = [e["node"]["handle"] for e in d2["pages"]["edges"] if "shop-fall-decor" in (e["node"]["body"] or "")]
print("pages referencing:", ph)
