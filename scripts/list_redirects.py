# -*- coding: utf-8 -*-
"""List every urlRedirect and show which of our old paths are covered."""
import http.client, io, json, ssl

ROOT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat"
env = {}
for l in io.open(ROOT + r"\reewii-seo\.env", encoding="utf-8-sig").read().splitlines():
    if "=" in l:
        k, v = l.split("=", 1); env[k.strip()] = v.strip().strip('"')
SHOP = env["SHOPIFY_SHOP"].replace(".myshopify.com", "") + ".myshopify.com"
API = env["SHOPIFY_API_VERSION"]
CTX = ssl.create_default_context(); CTX.check_hostname = False; CTX.verify_mode = ssl.CERT_NONE
C = http.client.HTTPSConnection("127.0.0.1", 7890, context=CTX, timeout=120)
C.set_tunnel(SHOP, 443)
b = ("grant_type=client_credentials&client_id=%s&client_secret=%s"
     % (env["SHOPIFY_CLIENT_ID"], env["SHOPIFY_CLIENT_SECRET"])).encode()
C.request("POST", "/admin/oauth/access_token", body=b,
          headers={"Content-Type": "application/x-www-form-urlencoded"})
tok = json.loads(C.getresponse().read().decode())["access_token"]
H = {"X-Shopify-Access-Token": tok, "Content-Type": "application/json"}

rows, cursor = [], None
while True:
    q = """query($c:String){ urlRedirects(first:250, after:$c){ pageInfo{hasNextPage endCursor}
      nodes{ path target } } }"""
    C.request("POST", "/admin/api/%s/graphql.json" % API,
              body=json.dumps({"query": q, "variables": {"c": cursor}}).encode(), headers=H)
    d = json.loads(C.getresponse().read().decode())
    if "errors" in d:
        print("ERR", json.dumps(d["errors"])[:400]); break
    ur = d["data"]["urlRedirects"]
    rows += ur["nodes"]
    if not ur["pageInfo"]["hasNextPage"]:
        break
    cursor = ur["pageInfo"]["endCursor"]

print("total redirects:", len(rows))
want = ["paper-towels", "fall-wall-mantel", "seasonal-decor", "seasonal-and-holiday-holiday-decor",
        "storage-shoe-storage", "japandi-home-office-desks", "garment-racks", "holiday-for-kids"]
idx = {r["path"]: r["target"] for r in rows}
for w in want:
    hits = [(p, t) for p, t in idx.items() if w in p]
    print("%-38s %s" % (w, hits if hits else "NO REDIRECT"))
