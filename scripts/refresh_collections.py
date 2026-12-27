# -*- coding: utf-8 -*-
"""Refresh dist/collections.json from the Admin API (handle + product count)."""
import http.client, io, json, ssl

ROOT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat"
D = ROOT + r"\reewii-open-data\dist"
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

q = """query($after:String){ collections(first:250, after:$after){
  pageInfo{ hasNextPage endCursor }
  nodes{ handle productsCount{ count } } } }"""
rows, after = [], None
while True:
    C.request("POST", "/admin/api/%s/graphql.json" % API,
              body=json.dumps({"query": q, "variables": {"after": after}}), headers=H)
    d = json.loads(C.getresponse().read().decode())
    blk = ((d.get("data") or {}).get("collections") or {})
    for n in blk.get("nodes") or []:
        rows.append([n["handle"], (n.get("productsCount") or {}).get("count", 0)])
    pi = blk.get("pageInfo") or {}
    if not pi.get("hasNextPage"):
        break
    after = pi.get("endCursor")

io.open(D + r"\collections.json", "w", encoding="utf-8").write(
    json.dumps({h: c for h, c in rows}, ensure_ascii=False, indent=0))
print("collections refreshed:", len(rows))
dead = {"glam-storage-cabinets", "glam-bookcases", "traditional-chair"}
print("deleted handles still present:", [h for h, c in rows if h in dead])
