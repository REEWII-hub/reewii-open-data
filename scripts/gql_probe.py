# -*- coding: utf-8 -*-
import io, json, ssl, time, urllib.parse, urllib.request
ENV = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-seo\.env"
P = {"http": "http://127.0.0.1:7890", "https": "http://127.0.0.1:7890"}
C = ssl.create_default_context(); C.check_hostname = False; C.verify_mode = ssl.CERT_NONE
O = urllib.request.build_opener(urllib.request.ProxyHandler(P), urllib.request.HTTPSHandler(context=C))
e = {}
for l in io.open(ENV, encoding="utf-8-sig").read().splitlines():
    if "=" in l:
        k, v = l.split("=", 1); e[k.strip()] = v.strip().strip('"')
SHOP = e["SHOPIFY_SHOP"].replace(".myshopify.com", ""); VER = e["SHOPIFY_API_VERSION"]
b = urllib.parse.urlencode({"grant_type": "client_credentials", "client_id": e["SHOPIFY_CLIENT_ID"],
                            "client_secret": e["SHOPIFY_CLIENT_SECRET"]}).encode()
tok = json.loads(O.open(urllib.request.Request("https://%s.myshopify.com/admin/oauth/access_token" % SHOP, data=b,
                                               headers={"Content-Type": "application/x-www-form-urlencoded"}), timeout=60).read())["access_token"]
url = "https://%s.myshopify.com/admin/api/%s/graphql.json" % (SHOP, VER)
for name, q, v in [
    ("shop", "{ shop { name } }", {}),
    ("products50", "query($c:String){products(first:50,after:$c,sortKey:ID){pageInfo{hasNextPage endCursor} edges{node{id handle productType}}}}", {}),
]:
    t0 = time.time()
    r = urllib.request.Request(url, data=json.dumps({"query": q, "variables": v}).encode(),
                               headers={"X-Shopify-Access-Token": tok, "Content-Type": "application/json"})
    d = json.loads(O.open(r, timeout=120).read().decode())
    dt = time.time() - t0
    if name == "shop":
        print(name, "%.1fs" % dt, d.get("data"))
    else:
        p = d["data"]["products"]
        print(name, "%.1fs" % dt, "edges", len(p["edges"]), "next", p["pageInfo"]["hasNextPage"],
              "cost", json.dumps(d.get("extensions", {}).get("cost", {}))[:120])
        print("sample:", [(x["node"]["productType"][:20] if x["node"]["productType"] else "", x["node"]["handle"][:20]) for x in p["edges"][:3]])
