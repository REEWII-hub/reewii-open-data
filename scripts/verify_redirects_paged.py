# -*- coding: utf-8 -*-
"""Paginate the redirects list to confirm our collection 301s still exist."""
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

want = {"/collections/" + w for w in
        ["glam-apartment-furniture", "japandi-bathroom-cabinet", "traditional-bedroom-bench",
         "japandi", "boho-furniture", "contemporary", "mid-century-modern", "shop-fall-decor",
         "glam-storage-cabinets", "glam-bookcases", "traditional-chair"]}
found = {}
since = None
pages = 0
while pages < 60:
    url = "/admin/api/%s/redirects.json?limit=250" % API + (
        "&since_id=%s" % since if since else "")
    C.request("GET", url, headers=H)
    r = C.getresponse()
    chunk = json.loads(r.read().decode()).get("redirects", [])
    if not chunk:
        break
    for x in chunk:
        if x["path"] in want:
            found[x["path"]] = x["target"]
    since = chunk[-1]["id"]
    pages += 1

print("scanned pages:", pages, "| matched:", len(found), "of", len(want))
for p in sorted(want):
    print("  %-40s -> %s" % (p, found.get(p, "MISSING")))
