# -*- coding: utf-8 -*-
"""Merge duplicate style collections: 301 then delete. Usage: merge_dups.py [--apply]"""
import http.client, io, json, ssl, sys, time

ROOT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat"
D = ROOT + r"\reewii-open-data\dist"
env = {}
for l in io.open(ROOT + r"\reewii-seo\.env", encoding="utf-8-sig").read().splitlines():
    if "=" in l:
        k, v = l.split("=", 1); env[k.strip()] = v.strip().strip('"')
SHOP = env["SHOPIFY_SHOP"].replace(".myshopify.com", "") + ".myshopify.com"
API = env["SHOPIFY_API_VERSION"]
CTX = ssl.create_default_context(); CTX.check_hostname = False; CTX.verify_mode = ssl.CERT_NONE
APPLY = "--apply" in sys.argv

import rwsock; C = rwsock.connect(SHOP, CTX)
b = ("grant_type=client_credentials&client_id=%s&client_secret=%s"
     % (env["SHOPIFY_CLIENT_ID"], env["SHOPIFY_CLIENT_SECRET"])).encode()
C.request("POST", "/admin/oauth/access_token", body=b,
          headers={"Content-Type": "application/x-www-form-urlencoded"})
tok = json.loads(C.getresponse().read().decode())["access_token"]
H = {"X-Shopify-Access-Token": tok, "Content-Type": "application/json"}

dups = json.load(io.open(D + r"\dup-groups.json", encoding="utf-8"))

# (doomed, keeper) chosen by inbound related-link count
PLAN = [
    ("glam-storage-cabinets", "traditional-cabinets"),
    ("glam-bookcases", "traditional-bookcases"),
    ("traditional-chair", "rustic-chairs"),
]

print("mode:", "APPLY" if APPLY else "dry-run")
for doomed, keeper in PLAN:
    if doomed not in dups or keeper not in dups:
        print("skip (missing):", doomed, keeper); continue
    print("%-26s -> %-24s  (%s items)" % (doomed, keeper, dups[doomed]["products"]))
    if not APPLY:
        continue

    # 1) REST redirect
    payload = json.dumps({"redirect": {"path": "/collections/" + doomed,
                                       "target": "/collections/" + keeper}})
    C.request("POST", "/admin/api/%s/redirects.json" % API, body=payload, headers=H)
    r = C.getresponse(); body = r.read().decode()
    print("   301:", r.status, body[:120])
    if r.status not in (200, 201):
        print("   abort delete for", doomed); continue

    # 2) delete collection
    m = """mutation($id:ID!){ collectionDelete(input:{id:$id}){ deletedCollectionId userErrors{ field message } } }"""
    C.request("POST", "/admin/api/%s/graphql.json" % API,
              body=json.dumps({"query": m, "variables": {"id": dups[doomed]["id"]}}), headers=H)
    d = json.loads(C.getresponse().read().decode())
    res = ((d.get("data") or {}).get("collectionDelete") or {})
    print("   delete:", res.get("deletedCollectionId"), "errors:", res.get("userErrors"))
    time.sleep(1)
