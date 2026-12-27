# -*- coding: utf-8 -*-
"""Verify the consolidation, list redirects, and refresh new-year-2027 FAQ."""
import http.client, io, json, os, re, ssl, sys, time

ROOT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat"
env = {}
for l in io.open(ROOT + r"\reewii-seo\.env", encoding="utf-8-sig").read().splitlines():
    if "=" in l:
        k, v = l.split("=", 1); env[k.strip()] = v.strip().strip('"')
SHOP = env["SHOPIFY_SHOP"].replace(".myshopify.com", "") + ".myshopify.com"
API = env["SHOPIFY_API_VERSION"]
CTX = ssl.create_default_context(); CTX.check_hostname = False; CTX.verify_mode = ssl.CERT_NONE
APPLY = "--apply" in sys.argv


def conn():
    C = http.client.HTTPSConnection("127.0.0.1", 7890, context=CTX, timeout=120)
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
        print("ERR", json.dumps(d["errors"], ensure_ascii=False)[:300])
    return d.get("data") or {}


KEEP = ["cleaning-supplies", "dried-flowers", "holiday-gifts", "seasonal-and-holiday-d-cor",
        "shoe-racks-and-cabinets", "traditional-home-office-furniture", "clothes-racks",
        "kids-furniture", "new-year-2027", "fall-dried-plants"]
GONE = ["paper-towels", "fall-wall-mantel", "seasonal-decor", "seasonal-and-holiday-holiday-decor",
        "storage-shoe-storage", "japandi-home-office-desks", "garment-racks", "holiday-for-kids"]

Q = """query($h:String!){ collectionByHandle(handle:$h){ id handle title
  productsCount{count} descriptionHtml seo{title description} } }"""

print("--- kept ---")
for h in KEEP:
    c = gql(Q, {"h": h}).get("collectionByHandle")
    if not c:
        print("%-38s MISSING" % h); continue
    txt = re.sub("<[^>]+>", " ", c["descriptionHtml"] or "")
    print("%-38s %-42s %4d items  body=%4d chars  seo=%s"
          % (h, c["title"][:42], c["productsCount"]["count"], len(" ".join(txt.split())),
             "Y" if (c["seo"] or {}).get("title") else "N"))

print("--- should be gone ---")
for h in GONE:
    print("%-38s %s" % (h, "still there!" if gql(Q, {"h": h}).get("collectionByHandle") else "gone"))

print("--- redirects ---")
d = gql("""{ urlRedirects(first:60, query:"path:collections"){ nodes{ path target } } }""", {})
nodes = ((d.get("urlRedirects") or {}).get("nodes") or [])
byp = {n["path"]: n["target"] for n in nodes}
for src in GONE:
    p = "/collections/" + src
    print("%-40s -> %s" % (p, byp.get(p, "NO REDIRECT")))

NY_FAQ = [
    ("What do I need to decorate for New Year 2027?",
     "Four 40 inch foil number balloons spelling 2-0-2-7, a metallic gold latex mix, confetti balloons, balloon sticks, warm white string lights and flameless candles. That covers a wall display, a ceiling cluster and a table that stays lit through midnight."),
    ("How many number balloons do I need for 2027?",
     "Four, because the year has four digits. Order two 2s, one 0 and one 7 in the same finish so the row reads evenly; each listing sells one digit, not the whole year."),
    ("Can number balloons be reused next year?",
     "Only if you keep them deflated and flat. Foil balloons sealed with a straw valve hold air for weeks, so most people inflate them for the night and store them folded in a book to press them flat."),
    ("Are flameless candles safe for a party with kids?",
     "Yes. They run on batteries, give off no heat and stay cool to the touch, which is why they work on a table where paper plates and balloon strings are within reach."),
    ("Should string lights go indoors or outdoors?",
     "The 300 LED set is rated for both. Indoors, drape it behind a balloon wall for a glow; outdoors, keep the plug and battery pack out of standing water and off wet grass."),
    ("How early should I set up a New Year balloon wall?",
     "The night before. Foil holds air for days, but latex starts to soften after about twelve hours, so the latex part is the last thing you inflate."),
]
faq = {"items": [{"q": q, "a": a} for q, a in NY_FAQ]}

nyd = gql("""query($h:String!){ collectionByHandle(handle:$h){ id } }""", {"h": "new-year-2027"})
cid = nyd["collectionByHandle"]["id"]
print("--- new-year-2027 faq (%d items) ---" % len(faq["items"]))
if APPLY:
    d = gql("""mutation($mf:[MetafieldsSetInput!]!){ metafieldsSet(metafields:$mf){
      metafields{ key namespace } userErrors{ field message } } }""",
            {"mf": [{"ownerId": cid, "namespace": "custom", "key": "faq_json",
                     "type": "json", "value": json.dumps(faq, ensure_ascii=False)}]})
    errs = ((d.get("metafieldsSet") or {}).get("userErrors") or [])
    print("faq set ->", "OK" if not errs else errs)
    time.sleep(1)
    d = gql("""query($id:ID!){ collection(id:$id){ metafield(namespace:"custom", key:"faq_json"){ value } } }""",
            {"id": cid})
    v = ((d.get("collection") or {}).get("metafield") or {}).get("value")
    print("faq readback bytes=%s items=%s" % (len(v or ""), len(json.loads(v)["items"]) if v else 0))
