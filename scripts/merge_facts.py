# -*- coding: utf-8 -*-
"""Full fact sheet for the merge / dedupe / rename work:
  - menus that reference the affected handles
  - each collection: type (ruleSet or manual), title, handle, product count
  - overlap detail for the 95% pair
  - full product list for the mislabelled ones
out: dist/merge-facts.json
"""
import http.client, io, json, os, ssl, time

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


def conn():
    C = http.client.HTTPSConnection("127.0.0.1", 7890, context=CTX, timeout=90)
    C.set_tunnel(SHOP, 443)
    b = ("grant_type=client_credentials&client_id=%s&client_secret=%s"
         % (env["SHOPIFY_CLIENT_ID"], env["SHOPIFY_CLIENT_SECRET"])).encode()
    C.request("POST", "/admin/oauth/access_token", body=b,
              headers={"Content-Type": "application/x-www-form-urlencoded"})
    tok = json.loads(C.getresponse().read().decode())["access_token"]
    return C, {"X-Shopify-Access-Token": tok, "Content-Type": "application/json"}


C, H = conn()


def gql(q, v):
    C.request("POST", "/admin/api/%s/graphql.json" % API,
              body=json.dumps({"query": q, "variables": v}).encode(), headers=H)
    d = json.loads(C.getresponse().read().decode())
    if "errors" in d:
        print("GQL ERROR", json.dumps(d["errors"])[:300])
    return d


TARGETS = ["holiday-gifts", "seasonal-decor",
           "seasonal-and-holiday-d-cor", "seasonal-and-holiday-holiday-decor",
           "shoe-racks-and-cabinets", "storage-shoe-storage",
           "japandi-home-office-desks", "traditional-home-office-furniture",
           "clothes-racks", "garment-racks",
           "new-year-2027", "thanksgiving-decor",
           "paper-towels", "holiday-for-kids", "fall-wall-mantel"]

Q = """query($h:String!){
  collectionByHandle(handle:$h){
    id handle title productsCount{count} updatedAt
    ruleSet{ appliedDisjunctively
      rules{ column relation condition } }
    seo{ title description }
    products(first:100, sortKey:BEST_SELLING){
      nodes{ id handle title productType vendor
             priceRangeV2{ minVariantPrice{ amount } } }
    }
  }
}"""

facts = {}
for h in TARGETS:
    d = gql(Q, {"h": h})
    col = (d.get("data") or {}).get("collectionByHandle")
    if not col:
        facts[h] = {"missing": True}
        print("%-38s MISSING" % h); continue
    facts[h] = col
    rules = col["ruleSet"]["rules"] if col["ruleSet"] else None
    print("\n%-38s %-30s %4d items  %s" % (
        h, col["title"][:30], col["productsCount"]["count"],
        "SMART " + json.dumps(rules, ensure_ascii=False)[:150] if rules else "MANUAL"))
    time.sleep(0.15)

# menus
st, body = conn()[0].getresponse if False else (None, None)

MENUQ = """{ menus(first:20){ nodes{ handle title
  items{ id title type resourceId url
    items{ id title type resourceId url } } } } }"""
d = gql(MENUQ, {})
menus = (d.get("data") or {}).get("menus", {}).get("nodes", [])
print("\nmenus:", [(m["handle"], len(m["items"])) for m in menus])


def walk(items, depth=0):
    out = []
    for it in items or []:
        url = (it.get("url") or "")
        rid = (it.get("resourceId") or "")
        out.append((depth, it.get("title"), it.get("type"), url, rid))
        out += walk(it.get("items"), depth + 1)
    return out


menu_refs = {}
for m in menus:
    for depth, title, typ, url, rid in walk(m["items"]):
        for h in TARGETS:
            if ("/collections/" + h) in (url or "") or h in (url or ""):
                menu_refs.setdefault(h, []).append(
                    {"menu": m["handle"], "depth": depth, "title": title, "url": url})

print("\nmenu references:")
for h in TARGETS:
    if h in menu_refs:
        print("  %-38s %s" % (h, [(r["menu"], r["depth"], r["title"]) for r in menu_refs[h]]))
    else:
        print("  %-38s (not in any menu)" % h)

json.dump({"collections": facts, "menu_refs": menu_refs,
           "menus": [{"handle": m["handle"], "title": m["title"], "items": walk(m["items"])}
                     for m in menus]},
          io.open(os.path.join(DIST, "merge-facts.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
print("\nsaved merge-facts.json")
