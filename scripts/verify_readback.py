# -*- coding: utf-8 -*-
"""Read back a sample of titles from the Admin API to confirm the writes are live."""
import json, io, http.client, ssl

ROOT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat"
env = {}
for l in io.open(ROOT + r"\reewii-seo\.env", encoding="utf-8-sig").read().splitlines():
    if "=" in l:
        k, v = l.split("=", 1); env[k.strip()] = v.strip().strip('"')
HOST = env["SHOPIFY_SHOP"].replace(".myshopify.com", "") + ".myshopify.com"
P = "/admin/api/%s/graphql.json" % env["SHOPIFY_API_VERSION"]
CTX = ssl.create_default_context(); CTX.check_hostname = False; CTX.verify_mode = ssl.CERT_NONE
C = http.client.HTTPSConnection("127.0.0.1", 7890, context=CTX, timeout=60); C.set_tunnel(HOST, 443)
b = ("grant_type=client_credentials&client_id=%s&client_secret=%s"
     % (env["SHOPIFY_CLIENT_ID"], env["SHOPIFY_CLIENT_SECRET"])).encode()
C.request("POST", "/admin/oauth/access_token", body=b,
          headers={"Content-Type": "application/x-www-form-urlencoded"})
TOK = json.loads(C.getresponse().read().decode())["access_token"]
H = {"X-Shopify-Access-Token": TOK, "Content-Type": "application/json"}

Q = 'query($id:ID!){product(id:$id){id title handle}}'
pl = json.load(io.open(ROOT + r"\reewii-open-data\dist\title-plan.json", encoding="utf-8"))
pl2 = json.load(io.open(ROOT + r"\reewii-open-data\dist\title-plan2.json", encoding="utf-8"))
samp = [pl[0], pl[3], pl[20], pl[200], pl[-1], pl2[0], pl2[-1]]

ok = 0
for p in samp:
    C.request("POST", P, body=json.dumps({"query": Q, "variables": {"id": p["id"]}}).encode(), headers=H)
    d = json.loads(C.getresponse().read().decode())
    prod = (d.get("data") or {}).get("product") or {}
    t = prod.get("title", "")
    same = (t == p["new"])
    ok += 1 if same else 0
    print(("OK      " if same else "MISMATCH"), p["handle"][:38], "|", t[-44:])
print("readback %d/%d match" % (ok, len(samp)))
