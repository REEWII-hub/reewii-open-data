# -*- coding: utf-8 -*-
"""① 打印 templates/page.room-tours.json 结构；② 探针 FAQ 里将用到的内链。"""
import io, json, re, urllib.request

ENV = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-seo\.env"


def env():
    d = {}
    for line in io.open(ENV, encoding="utf-8-sig"):
        line = line.strip()
        if "=" in line and not line.startswith("#"):
            k, v = line.split("=", 1)
            d[k.strip()] = v.strip().strip('"').strip("'")
    return d


E = env()
SHOP, VER = E["SHOPIFY_SHOP"], E.get("SHOPIFY_API_VERSION", "2026-10")
body = {"client_id": E["SHOPIFY_CLIENT_ID"], "client_secret": E["SHOPIFY_CLIENT_SECRET"],
        "grant_type": "client_credentials"}
TOK = json.loads(urllib.request.urlopen(urllib.request.Request(
    "https://%s/admin/oauth/access_token" % SHOP, data=json.dumps(body).encode(),
    headers={"Content-Type": "application/json"}), timeout=40).read())["access_token"]


def gql(q, v=None):
    req = urllib.request.Request("https://%s/admin/api/%s/graphql.json" % (SHOP, VER),
                                 data=json.dumps({"query": q, "variables": v or {}}).encode(),
                                 headers={"Content-Type": "application/json", "X-Shopify-Access-Token": TOK})
    return json.loads(urllib.request.urlopen(req, timeout=90).read())["data"]


Q = """query($id:ID!,$f:[String!]!){ theme(id:$id){ files(filenames:$f){ nodes{ filename body{ ... on OnlineStoreThemeFileBodyText { content } } } } } }"""
c = gql(Q, {"id": E["SHOPIFY_THEME_ID"], "f": ["templates/page.room-tours.json"]})["theme"]["files"]["nodes"][0]["body"]["content"]
print("=== page.room-tours.json (", len(c), "chars ) ===")
print(c)

OP = urllib.request.build_opener(urllib.request.ProxyHandler({}))
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120 Safari/537.36", "Cache-Control": "no-cache"}
LINKS = ["/pages/inspiration", "/pages/inspiration-living-room", "/pages/inspiration-bedroom",
         "/pages/inspiration-dining-room", "/pages/inspiration-outdoor", "/pages/inspiration-home-office",
         "/pages/shop-by-style", "/pages/customer-room-tours", "/pages/open-data",
         "/pages/sofa-sizes", "/pages/rug-sizes", "/pages/lighting-placement", "/pages/mattress-sizes",
         "/pages/nightstand-height", "/pages/bedroom-circulation", "/pages/dresser-clearance",
         "/pages/dining-table-sizes", "/pages/dining-chair-pullout", "/pages/desk-chair-clearance",
         "/pages/bookshelf-depth-sizes", "/pages/furniture-clearance-dimensions",
         "/collections/living-room", "/collections/bedroom", "/collections/dining-and-kitchen",
         "/collections/outdoor", "/collections/home-office", "/collections/storage",
         "/collections/japandi", "/collections/scandinavian", "/collections/mid-century-modern",
         "/collections/farmhouse", "/collections/industrial", "/collections/minimalist",
         "/collections/traditional", "/collections/glam", "/collections/rustic", "/collections/contemporary"]
print("\n=== link probe ===")
bad = []
for l in LINKS:
    try:
        r = OP.open(urllib.request.Request("https://reewii.com" + l, headers=UA), timeout=60)
        code = r.getcode()
        r.read(2000)
    except urllib.error.HTTPError as e:
        code = e.code
    except Exception as e:
        code = "ERR"
    flag = "OK" if code == 200 else "!! %s" % code
    if code != 200:
        bad.append(l)
    print("%-46s %s" % (l, flag))
print("bad:", bad)
