# -*- coding: utf-8 -*-
"""Audit every collection template: does it contain a collection-description section,
and how many collections are assigned to it."""
import http.client, io, json, ssl, re

ROOT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat"
env = {}
for l in io.open(ROOT + r"\reewii-seo\.env", encoding="utf-8-sig").read().splitlines():
    if "=" in l:
        k, v = l.split("=", 1); env[k.strip()] = v.strip().strip('"')
SHOP = env["SHOPIFY_SHOP"].replace(".myshopify.com", "") + ".myshopify.com"
API = env["SHOPIFY_API_VERSION"]
THEME = env["SHOPIFY_THEME_ID"].split("/")[-1]
CTX = ssl.create_default_context(); CTX.check_hostname = False; CTX.verify_mode = ssl.CERT_NONE
import rwsock; C = rwsock.connect(SHOP, CTX)
b = ("grant_type=client_credentials&client_id=%s&client_secret=%s"
     % (env["SHOPIFY_CLIENT_ID"], env["SHOPIFY_CLIENT_SECRET"])).encode()
C.request("POST", "/admin/oauth/access_token", body=b,
          headers={"Content-Type": "application/x-www-form-urlencoded"})
tok = json.loads(C.getresponse().read().decode())["access_token"]
H = {"X-Shopify-Access-Token": tok, "Content-Type": "application/json"}

C.request("GET", "/admin/api/%s/themes/%s/assets.json" % (API, THEME), headers=H)
assets = json.loads(C.getresponse().read().decode())["assets"]
keys = sorted(a["key"] for a in assets if a["key"].startswith("templates/collection") and a["key"].endswith(".json"))
print("collection templates:", len(keys))

desc = {}
for k in keys:
    C.request("GET", "/admin/api/%s/themes/%s/assets.json?asset[key]=%s" % (API, THEME, k), headers=H)
    val = json.loads(C.getresponse().read().decode())["asset"]["value"]
    J = json.loads(val)
    has = any((v or {}).get("type") == "collection-description" for v in J.get("sections", {}).values())
    desc[k] = has

# collections per template suffix
suffix_count = {}
cur = None
q = """query($c:String){ collections(first:100, after:$c){ pageInfo{hasNextPage endCursor}
  nodes{ handle templateSuffix } } }"""
while True:
    C.request("POST", "/admin/api/%s/graphql.json" % API,
              body=json.dumps({"query": q, "variables": {"c": cur}}).encode(), headers=H)
    d = json.loads(C.getresponse().read().decode())
    cs = d["data"]["collections"]
    for n in cs["nodes"]:
        su = n["templateSuffix"] or ""
        suffix_count.setdefault(su, []).append(n["handle"])
    if not cs["pageInfo"]["hasNextPage"]:
        break
    cur = cs["pageInfo"]["endCursor"]

print("\n%-42s %-14s %-6s %s" % ("template", "desc?", "colls", "example handles"))
rows = []
for k, has in sorted(desc.items()):
    su = k.replace("templates/collection", "").replace(".json", "").lstrip(".")
    if k == "templates/collection.json":
        su = ""
    hs = suffix_count.get(su, [])
    rows.append((not has, -len(hs), k, has, len(hs), hs[:3]))
for _, _, k, has, n, ex in sorted(rows):
    print("%-42s %-14s %-6d %s" % (k, "YES" if has else "NO", n, ", ".join(ex)))
print("\ntotal collections:", sum(len(v) for v in suffix_count.values()))
print("collections on templates WITHOUT description section:",
      sum(len(suffix_count.get(k.replace('templates/collection', '').replace('.json', '').lstrip('.'), []))
          for k, has in desc.items() if not has))
