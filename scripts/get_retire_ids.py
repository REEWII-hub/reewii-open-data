# -*- coding: utf-8 -*-
import io, json, urllib.request, urllib.parse

env = dict(l.strip().split("=", 1) for l in
           io.open(r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-seo\.env",
                   encoding="utf-8-sig").read().splitlines()
           if "=" in l and not l.strip().startswith("#"))
S = env["SHOPIFY_SHOP"].replace(".myshopify.com", "") + ".myshopify.com"
b = urllib.parse.urlencode({"grant_type": "client_credentials",
                            "client_id": env["SHOPIFY_CLIENT_ID"],
                            "client_secret": env["SHOPIFY_CLIENT_SECRET"]}).encode()
T = json.loads(urllib.request.urlopen(
    urllib.request.Request("https://%s/admin/oauth/access_token" % S, data=b), timeout=30).read())["access_token"]

Q = 'query($h:String!){collectionByHandle(handle:$h){id handle title}}'
out = {}
for h in ["bathroom-storage", "bath-accessories-cat2", "office-storage-light",
          "fall-gift-basket", "fall-dish-cloths-dish-towels"]:
    payload = json.dumps({"query": Q, "variables": {"h": h}}).encode()
    r = json.loads(urllib.request.urlopen(urllib.request.Request(
        "https://%s/admin/api/%s/graphql.json" % (S, env["SHOPIFY_API_VERSION"]), data=payload,
        headers={"X-Shopify-Access-Token": T, "Content-Type": "application/json"}), timeout=30).read())
    c = r["data"]["collectionByHandle"]
    num = c["id"].rsplit("/", 1)[-1]
    out[h] = num
    print("%-32s %s  %s" % (h, num, c["title"]))

io.open(r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data\dist\retire_numeric_ids.json",
        "w", encoding="utf-8").write(json.dumps(out, indent=1))
