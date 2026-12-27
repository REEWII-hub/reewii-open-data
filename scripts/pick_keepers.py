# -*- coding: utf-8 -*-
"""Resolve each handle individually (productsCount is a Count object in 2026-10)."""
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

graph = json.load(io.open(D + r"\related-graph.json", encoding="utf-8"))
inbound = {}
for src, targets in graph.items():
    for t in (targets if isinstance(targets, list) else []):
        th = t.get("handle") if isinstance(t, dict) else t
        if th:
            inbound[th] = inbound.get(th, 0) + 1

q = """query($h:String!){ collectionByHandle(handle:$h){ id handle title
  productsCount{ count } metafield(namespace:"custom", key:"seo_noindex"){ value } } }"""
handles = ["glam-storage-cabinets", "traditional-cabinets", "glam-bookcases",
           "traditional-bookcases", "rustic-chairs", "traditional-chair",
           "glam-dining", "traditional-dining"]
out = {}
for h in handles:
    C.request("POST", "/admin/api/%s/graphql.json" % API,
              body=json.dumps({"query": q, "variables": {"h": h}}), headers=H)
    d = json.loads(C.getresponse().read().decode())
    col = (d.get("data") or {}).get("collectionByHandle")
    if not col:
        print("%-26s MISSING  %s" % (h, json.dumps(d.get("errors") or d)[:120]))
        continue
    pc = (col.get("productsCount") or {}).get("count")
    out[h] = {"id": col["id"], "products": pc, "title": col.get("title"),
              "noindex": (col.get("metafield") or {}).get("value")}
    print("%-26s products=%-5s in=%-3s %s | %s" % (h, pc, inbound.get(h, 0), col["id"], col.get("title")))
io.open(D + r"\dup-groups.json", "w", encoding="utf-8").write(json.dumps(out, ensure_ascii=False, indent=1))
print("saved dist/dup-groups.json")
