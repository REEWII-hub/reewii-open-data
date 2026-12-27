# -*- coding: utf-8 -*-
"""Save the open-data page body and show the top ~2500 chars of visible markup."""
import io, json, re, urllib.request

ENV = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-seo\.env"
cfg = {}
for line in io.open(ENV, encoding="utf-8-sig").read().splitlines():
    if "=" in line:
        k, v = line.split("=", 1)
        cfg[k.strip()] = v.strip()
SHOP, VER = cfg["SHOPIFY_SHOP"], cfg["SHOPIFY_API_VERSION"]
tok = json.load(urllib.request.urlopen(urllib.request.Request(
    "https://%s/admin/oauth/access_token" % SHOP,
    data=json.dumps({"client_id": cfg["SHOPIFY_CLIENT_ID"],
                     "client_secret": cfg["SHOPIFY_CLIENT_SECRET"],
                     "grant_type": "client_credentials"}).encode(),
    headers={"Content-Type": "application/json"}), timeout=60))["access_token"]
URL = "https://%s/admin/api/%s/graphql.json" % (SHOP, VER)


def gql(q, v=None):
    req = urllib.request.Request(URL, data=json.dumps({"query": q, "variables": v or {}}).encode(),
                                 headers={"Content-Type": "application/json",
                                          "X-Shopify-Access-Token": tok})
    return json.load(urllib.request.urlopen(req, timeout=90))


res = gql("""query{ pages(first:5,query:"handle:open-data"){ nodes{ id handle title body } } }""")
n = res["data"]["pages"]["nodes"][0]
io.open(r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data\dist\open_data_body_before_qa.html",
        "w", encoding="utf-8").write(n["body"])
print("id:", n["id"], "| body chars:", len(n["body"]))
i = n["body"].find("</style>")
print("---- after last </style> (first 1800 chars of visible markup) ----")
print(n["body"][i:i + 1800] if i > 0 else n["body"][:1800])
