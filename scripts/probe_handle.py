# -*- coding: utf-8 -*-
import io, json, ssl, urllib.parse, urllib.request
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
q = "query($h:String!){ productByIdentifier(identifier:{handle:$h}){ id handle productType } }"
for h in ["black-flower-modern-ceiling-fans-with-lights-low-profile", "curved-glass-table-lamp-set-of-2"]:
    r = urllib.request.Request(url, data=json.dumps({"query": q, "variables": {"h": h}}).encode(),
                               headers={"X-Shopify-Access-Token": tok, "Content-Type": "application/json"})
    d = json.loads(O.open(r, timeout=60).read().decode())
    print(h, "->", json.dumps(d.get("data"), ensure_ascii=False)[:300], str(d.get("errors"))[:200])
