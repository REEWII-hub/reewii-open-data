# -*- coding: utf-8 -*-
"""Check every product handle hardcoded in the Style Hub table is still a live product."""
import http.client, io, json, re, ssl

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

src = io.open(ROOT + r"\reewii-open-data\dist\theme_all\sections__page-style-hub.liquid", encoding="utf-8").read()
prods = re.findall(r"([a-z0-9\-]+)~[^~]*~\$[0-9.]+~", src)
prods = list(dict.fromkeys(prods))
print("unique handles in table:", len(prods))

Q = 'query($q:String!){products(first:100, query:$q){nodes{handle status}}}'
found = set()
for i in range(0, len(prods), 20):
    chunk = prods[i:i + 20]
    q = " OR ".join("handle:%s" % h for h in chunk)
    C.request("POST", "/admin/api/%s/graphql.json" % API, headers=H,
              body=json.dumps({"query": Q, "variables": {"q": q}}))
    r = json.loads(C.getresponse().read().decode())
    if "errors" in r:
        print("ERR", json.dumps(r["errors"])[:200]); break
    for n in r["data"]["products"]["nodes"]:
        found.add(n["handle"])
        if n["status"] != "ACTIVE":
            print("  not active:", n["status"], n["handle"][:60])

missing = [h for h in prods if h not in found]
print("resolved:", len(found), "| missing:", len(missing))
for h in missing:
    print("  MISSING:", h)
