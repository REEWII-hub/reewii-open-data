# -*- coding: utf-8 -*-
"""Exact set equality among suspect style collections + menu reference map."""
import http.client, io, json, os, ssl, sys, time

ROOT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat"
DIST = os.path.join(ROOT, "reewii-open-data", "dist")
env = {}
for l in io.open(ROOT + r"\reewii-seo\.env", encoding="utf-8-sig").read().splitlines():
    if "=" in l:
        k, v = l.split("=", 1); env[k.strip()] = v.strip().strip('"')
SHOP = env["SHOPIFY_SHOP"].replace(".myshopify.com", "") + ".myshopify.com"
API = env["SHOPIFY_API_VERSION"]
CTX = ssl.create_default_context(); CTX.check_hostname = False; CTX.verify_mode = ssl.CERT_NONE


def conn():
    C = http.client.HTTPSConnection("127.0.0.1", 7890, context=CTX, timeout=180)
    C.set_tunnel(SHOP, 443)
    b = ("grant_type=client_credentials&client_id=%s&client_secret=%s"
         % (env["SHOPIFY_CLIENT_ID"], env["SHOPIFY_CLIENT_SECRET"])).encode()
    C.request("POST", "/admin/oauth/access_token", body=b,
              headers={"Content-Type": "application/x-www-form-urlencoded"})
    tok = json.loads(C.getresponse().read().decode())["access_token"]
    return C, {"X-Shopify-Access-Token": tok, "Content-Type": "application/json"}


C, H = conn()


def gql(q, v=None, tries=3):
    for i in range(tries):
        try:
            C.request("POST", "/admin/api/%s/graphql.json" % API,
                      body=json.dumps({"query": q, "variables": v}).encode(), headers=H)
            d = json.loads(C.getresponse().read().decode())
            if "errors" in d:
                print("ERR", json.dumps(d["errors"], ensure_ascii=False)[:220])
            return d.get("data") or {}
        except Exception as e:
            print("retry", type(e).__name__); time.sleep(2)
    return {}


# ---- menus first (cheap, tells us which handles are load bearing)
MENU_Q = """{ menus(first:50){ nodes{ handle items{ title url resourceId
  items{ title url resourceId items{ title url resourceId } } } } } }"""
menus = gql(MENU_Q).get("menus", {}).get("nodes", [])
ref = {}


def walk(items, menu, depth=0):
    for it in items or []:
        u = it.get("url") or ""
        rid = it.get("resourceId") or ""
        key = None
        if "/collections/" in u:
            key = u.split("/collections/")[-1].split("?")[0].strip("/")
        elif rid:
            key = "gid:" + rid.split("/")[-1]
        if key:
            ref.setdefault(key, []).append("%s/%d:%s" % (menu, depth, it.get("title", "")[:26]))
        walk(it.get("items"), menu, depth + 1)


for m in menus:
    walk(m.get("items"), m["handle"])
print("menus:", len(menus), "collection refs:", sum(len(v) for v in ref.values()))

# ---- then product sets
GROUPS = {
    "contemporary": ["contemporary", "contemporary-bedroom-furniture", "contemporary-dining-room-furniture",
                     "contemporary-home-furniture", "contemporary-kitchen-furniture",
                     "contemporary-living-room-furniture"],
    "farmhouse": ["farmhouse", "farmhouse-bedroom-furniture", "farmhouse-dining-room-furniture",
                  "farmhouse-home-furniture", "farmhouse-kitchen-furniture",
                  "farmhouse-living-room-furniture"],
    "mid-century": ["mid-century-modern", "mid-century-modern-bedroom-furniture",
                    "mid-century-modern-dining-room-furniture", "mid-century-modern-home-furniture",
                    "mid-century-modern-living-room-furniture"],
    "shabby-chic": ["shabby-chic-bathroom-furniture", "shabby-chic-bedroom-furniture",
                    "shabby-chic-dining-room-furniture", "shabby-chic-entryway-furniture",
                    "shabby-chic-home-furniture", "shabby-chic-home-office-furniture",
                    "shabby-chic-kitchen-furniture", "shabby-chic-living-room-furniture",
                    "shabby-chic-outdoor-furniture", "shabby-chic-small-space-furniture"],
    "french-country": ["french-country-bathroom-furniture", "french-country-bedroom-furniture",
                       "french-country-dining-room-furniture", "french-country-entryway-furniture",
                       "french-country-home-furniture", "french-country-home-office-furniture",
                       "french-country-kitchen-furniture", "french-country-living-room-furniture",
                       "french-country-outdoor-furniture", "french-country-small-space-furniture"],
    "boho": ["boho-living-room-furniture", "boho-nightstands",
             "boho-small-space-furniture", "boho-studio-apartment-furniture"],
    "japandi": ["japandi-bathroom-cabinet", "japandi-bathroom-furniture", "japandi-bedroom-bench",
                "japandi-dining-room-furniture", "japandi-outdoor-bench",
                "japandi-home-office-furniture", "japandi-outdoor-furniture", "japandi-outdoor-table",
                "japandi-coffee-tables", "japandi-sofa-tables",
                "japandi-home-office-chair", "japandi-living-room-furniture"],
    "traditional": ["traditional-bedroom-bench", "traditional-bedroom-furniture",
                    "traditional-bookcases", "traditional-dining-room-chairs",
                    "traditional-living-room-furniture", "traditional-outdoor-furniture",
                    "traditional-chair", "traditional-chairs-accent-seating",
                    "traditional-bathroom-furniture", "traditional-bed-frames",
                    "traditional-entryway-cabinet", "traditional-outdoor-bench",
                    "traditional-cabinets", "traditional-entryway-furniture",
                    "traditional-entryway-tables", "traditional-saunas"],
    "glam": ["glam-bookcases", "glam-desks-work-surfaces", "glam-kitchen-furniture",
             "glam-dining-room-furniture", "glam-television-stands",
             "glam", "glam-apartment-furniture", "glam-home-furniture",
             "glam-patio-bistro-sets", "glam-sofa",
             "glam-end-tables-1", "glam-outdoor-furniture",
             "glam-bedroom-sets", "glam-entryway-furniture",
             "glam-dining-room-chairs", "glam-end-tables"],
    "rustic": ["rustic-chairs", "rustic-table", "rustic-desks-work-surfaces",
               "rustic-outdoor-furniture", "rustic-bed-frames", "rustic-bedroom-furniture",
               "rustic-cabinets", "rustic-trash-cans", "rustic", "rustic-bathroom-storage"],
    "scandinavian": ["scandinavian-bedroom-furniture", "scandinavian-home-furniture"],
    "modern": ["modern-bathroom-furniture", "modern-sofa"],
}

ID_Q = """query($h:String!){ collectionByHandle(handle:$h){ id productsCount{count} } }"""
PROD_Q = """query($id:ID!, $c:String){ collection(id:$id){ products(first:100, after:$c){
  pageInfo{hasNextPage endCursor} nodes{ id } } } }"""


def pset(handle):
    d = gql(ID_Q, {"h": handle})
    c = d.get("collectionByHandle")
    if not c:
        return None, None
    ids, cur = [], None
    while True:
        d = gql(PROD_Q, {"id": c["id"], "c": cur})
        p = (d.get("collection") or {}).get("products")
        if not p:
            break
        ids += [n["id"] for n in p["nodes"]]
        if not p["pageInfo"]["hasNextPage"] or len(ids) > 600:
            break
        cur = p["pageInfo"]["endCursor"]
    return c, set(ids)


out = {}
for style, handles in GROUPS.items():
    print("\n===== %s =====" % style)
    data = {}
    for h in handles:
        c, s = pset(h)
        if not c:
            print("  %-50s MISSING" % h); continue
        data[h] = s
        mref = ref.get(h) or []
        print("  %-50s %4d  menu=%s" % (h, len(s), "; ".join(mref[:3]) if mref else "-"))
        time.sleep(0.3)
    # exact equal sets
    seen = {}
    for h, s in data.items():
        k = tuple(sorted(s))
        seen.setdefault(k, []).append(h)
    for k, hs in seen.items():
        if len(hs) > 1:
            print("  >> IDENTICAL SET (%d items): %s" % (len(k), ", ".join(sorted(hs))))
    out[style] = {h: sorted(s) for h, s in data.items()}

json.dump({"sets": out, "menu_refs": ref}, io.open(os.path.join(DIST, "style-set-equality.json"),
                                                   "w", encoding="utf-8"), ensure_ascii=False)
print("\nsaved dist/style-set-equality.json")
