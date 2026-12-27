# -*- coding: utf-8 -*-
"""Create the redirects that the failed GraphQL mutation never created (REST API)."""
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

PAIRS = [("/collections/glam-apartment-furniture", "/collections/glam-home-furniture"),
         ("/collections/japandi-bathroom-cabinet", "/collections/japandi-bathroom-furniture"),
         ("/collections/traditional-bedroom-bench", "/collections/traditional-bedroom-furniture")]

for path, target in PAIRS:
    C.request("POST", "/admin/api/%s/redirects.json" % API,
              body=json.dumps({"redirect": {"path": path, "target": target}}).encode(), headers=H)
    r = C.getresponse(); raw = r.read().decode()
    print(path, r.status, raw[:180].replace("\n", " "))
