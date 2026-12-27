# -*- coding: utf-8 -*-
"""Check theme references for the deletion candidates, and sample narrow-but-large collections."""
import http.client, io, json, os, re, ssl, time

ROOT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat"
DIST = os.path.join(ROOT, "reewii-open-data", "dist")
env = {}
for l in io.open(ROOT + r"\reewii-seo\.env", encoding="utf-8-sig").read().splitlines():
    if "=" in l:
        k, v = l.split("=", 1); env[k.strip()] = v.strip().strip('"')
SHOP = env["SHOPIFY_SHOP"].replace(".myshopify.com", "") + ".myshopify.com"
API = env["SHOPIFY_API_VERSION"]
THEME = env["SHOPIFY_THEME_ID"].split("/")[-1]
CTX = ssl.create_default_context(); CTX.check_hostname = False; CTX.verify_mode = ssl.CERT_NONE

C = http.client.HTTPSConnection("127.0.0.1", 7890, context=CTX, timeout=180)
C.set_tunnel(SHOP, 443)
b = ("grant_type=client_credentials&client_id=%s&client_secret=%s"
     % (env["SHOPIFY_CLIENT_ID"], env["SHOPIFY_CLIENT_SECRET"])).encode()
C.request("POST", "/admin/oauth/access_token", body=b,
          headers={"Content-Type": "application/x-www-form-urlencoded"})
tok = json.loads(C.getresponse().read().decode())["access_token"]
H = {"X-Shopify-Access-Token": tok, "Content-Type": "application/json"}


def gql(q, v=None):
    C.request("POST", "/admin/api/%s/graphql.json" % API,
              body=json.dumps({"query": q, "variables": v}).encode(), headers=H)
    d = json.loads(C.getresponse().read().decode())
    if "errors" in d:
        print("ERR", json.dumps(d["errors"], ensure_ascii=False)[:200])
    return d.get("data") or {}


CANDS = ["japandi-bathroom-cabinet", "traditional-bedroom-bench", "glam-apartment-furniture",
         "glam", "traditional-chair", "traditional-entryway-tables",
         "traditional-entryway-cabinet", "glam-patio-bistro-sets", "japandi-outdoor-bench"]

# ---------- theme asset scan
C.request("GET", "/admin/api/%s/themes/%s/assets.json" % (API, THEME), headers=H)
assets = json.loads(C.getresponse().read().decode())["assets"]
files = [a["key"] for a in assets
         if (a["key"].startswith("templates/") and a["key"].endswith(".json"))
         or (a["key"].startswith("sections/") and a["key"].endswith(".liquid"))
         or a["key"] in ("layout/theme.liquid",)]
print("scanning %d theme files for %d handles" % (len(files), len(CANDS)))
hits = {}
for i, key in enumerate(files):
    for attempt in range(2):
        try:
            C.request("GET", "/admin/api/%s/themes/%s/assets.json?asset[key]=%s" % (API, THEME, key), headers=H)
            r = C.getresponse()
            if r.status != 200:
                break
            v = json.loads(r.read().decode())["asset"]["value"]
            for c in CANDS:
                if re.search(r"collections\\?/%s(?![\w-])" % re.escape(c), v):
                    hits.setdefault(c, []).append(key)
            break
        except Exception as e:
            if attempt:
                print("  skip", key, type(e).__name__)
            time.sleep(1)
print("\n--- theme references ---")
for c in CANDS:
    print("%-34s %s" % (c, ", ".join(hits[c]) if c in hits else "none"))

# ---------- title samples
SAMPLES = ["boho-nightstands", "japandi-nightstands", "modern-coffee-tables", "modern-dressers",
           "glam-buffets-sideboards", "traditional-storage-cabinets", "modern-shoe-cabinets",
           "glam-home-office-desks", "japandi-shoe-cabinet"]
Q = """query($h:String!){ collectionByHandle(handle:$h){ productsCount{count}
  products(first:14){ nodes{ title productType } } } }"""
print("\n--- title samples ---")
for h in SAMPLES:
    d = gql(Q, {"h": h}).get("collectionByHandle")
    if not d:
        print("\n%-30s MISSING" % h); continue
    print("\n%-30s %d items" % (h, d["productsCount"]["count"]))
    for n in d["products"]["nodes"]:
        print("   [%s] %s" % ((n["productType"] or "-")[:22], n["title"][:88]))
