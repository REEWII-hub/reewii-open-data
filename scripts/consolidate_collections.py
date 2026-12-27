# -*- coding: utf-8 -*-
"""Consolidate duplicate collections, rename mislabelled ones, rebuild new-year-2027.

Order matters:
  1. repoint theme templates that reference a handle before that handle disappears
  2. create the 301 first, then rename/delete so the old URL never 404s
  3. rebuild new-year-2027 with real New Year party products

  python consolidate_collections.py            # dry run
  python consolidate_collections.py --apply
"""
import http.client, io, json, os, re, ssl, sys, time

ROOT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat"
DIST = os.path.join(ROOT, "reewii-open-data", "dist")
LOG = os.path.join(DIST, "consolidate.log")
APPLY = "--apply" in sys.argv

env = {}
for l in io.open(ROOT + r"\reewii-seo\.env", encoding="utf-8-sig").read().splitlines():
    if "=" in l:
        k, v = l.split("=", 1); env[k.strip()] = v.strip().strip('"')
SHOP = env["SHOPIFY_SHOP"].replace(".myshopify.com", "") + ".myshopify.com"
API = env["SHOPIFY_API_VERSION"]
THEME = env["SHOPIFY_THEME_ID"].split("/")[-1]
CTX = ssl.create_default_context(); CTX.check_hostname = False; CTX.verify_mode = ssl.CERT_NONE


def newconn():
    C = http.client.HTTPSConnection("127.0.0.1", 7890, context=CTX, timeout=120)
    C.set_tunnel(SHOP, 443)
    b = ("grant_type=client_credentials&client_id=%s&client_secret=%s"
         % (env["SHOPIFY_CLIENT_ID"], env["SHOPIFY_CLIENT_SECRET"])).encode()
    C.request("POST", "/admin/oauth/access_token", body=b,
              headers={"Content-Type": "application/x-www-form-urlencoded"})
    tok = json.loads(C.getresponse().read().decode())["access_token"]
    return C, {"X-Shopify-Access-Token": tok, "Content-Type": "application/json"}


C, H = newconn()


def gql(q, v, retry=2):
    global C, H
    for attempt in range(retry + 1):
        try:
            C.request("POST", "/admin/api/%s/graphql.json" % API,
                      body=json.dumps({"query": q, "variables": v}).encode(), headers=H)
            d = json.loads(C.getresponse().read().decode())
            if "errors" in d:
                log("GQL ERROR " + json.dumps(d["errors"], ensure_ascii=False)[:400])
            return d
        except Exception as e:
            log("conn error %s, reconnecting" % type(e).__name__)
            time.sleep(2)
            C, H = newconn()
    return {}


def rest_put(key, value):
    C2, H2 = newconn()
    payload = json.dumps({"asset": {"key": key, "value": value}}).encode()
    C2.request("PUT", "/admin/api/%s/themes/%s/assets.json" % (API, THEME), body=payload, headers=H2)
    r = C2.getresponse()
    return r.status, r.read().decode()[:160]


def rest_get(key):
    C2, H2 = newconn()
    C2.request("GET", "/admin/api/%s/themes/%s/assets.json?asset[key]=%s" % (API, THEME, key), headers=H2)
    r = C2.getresponse()
    if r.status != 200:
        return None
    return json.loads(r.read().decode())["asset"]["value"]


def log(m):
    line = "%s %s" % (time.strftime("%H:%M:%S"), m)
    print(line, flush=True)
    with io.open(LOG, "a", encoding="utf-8") as f:
        f.write(line + "\n")


def col(handle):
    d = gql("""query($h:String!){ collectionByHandle(handle:$h){
      id handle title productsCount{count} } }""", {"h": handle})
    return (d.get("data") or {}).get("collectionByHandle")


# ---------------------------------------------------------------- phase 1: theme
THEME_FIXES = [
    ("templates/page.inspiration-home-office.json",
     "/collections/japandi-home-office-desks",
     "/collections/japandi-home-office-furniture"),
    ("templates/collection.fall-decor.json",
     "shopify://collections/fall-wall-mantel",
     "shopify://collections/fall-dried-plants"),
    ("sections/fall-space-tiles.liquid",
     "/collections/fall-wall-mantel",
     "/collections/fall-dried-plants"),
]

# ------------------------------------------------------- phase 2: rename + 301
RENAMES = [
    ("paper-towels", "cleaning-supplies", "Cleaning Supplies & Paper Goods",
     "Trash bags, paper towels, sponges, gloves and surface cleaners for everyday housework.",
     "household cleaning supplies"),
    ("fall-wall-mantel", "dried-flowers", "Dried Flowers & Preserved Stems",
     "Dried and preserved stems - pampas, eucalyptus, lavender and orange slices - for wall and vase displays.",
     "dried and preserved flowers"),
]

# ------------------------------------------------------- phase 3: merge + 301
MERGES = [
    ("seasonal-decor", "holiday-gifts", "identical 746-product set; keep the one wired into the christmas template"),
    ("seasonal-and-holiday-holiday-decor", "seasonal-and-holiday-d-cor", "same smart rule, same 216 items"),
    ("storage-shoe-storage", "shoe-racks-and-cabinets", "same smart rule, same 190 items"),
    ("japandi-home-office-desks", "traditional-home-office-furniture", "identical 128 manual items; target is in shop-by-style menu"),
    ("garment-racks", "clothes-racks", "95% overlap; target is in shop-by-room menu"),
    ("holiday-for-kids", "kids-furniture", "64-item grab bag of cat trees and party napkins; target is the curated kids page"),
]

RETITLES = [
    ("seasonal-and-holiday-d-cor", "Seasonal and Holiday Decor"),
    ("shoe-racks-and-cabinets", "Shoe Racks & Cabinets"),
    ("seasonal-decor", "Seasonal Decor"),
]

# ------------------------------------------------- phase 4: rebuild new year
NEWYEAR_PICK = []  # filled from newyear-pool.json

NEWYEAR_SEO = ("New Year 2027 Party Decor & Balloons | ReeWii",
               "Number balloons for 2027, metallic gold latex, confetti balloons, warm white string lights and flameless candles for New Year tables.")

NEWYEAR_HTML = """<p>New Year 2027 covers the pieces a countdown actually needs: 40 inch foil number balloons to spell out the year, metallic gold latex and confetti balloons, balloon sticks, warm white string lights, and flameless candles for a table that has to stay lit all evening.</p>
<p>Number balloons are sold one digit at a time, so a 2027 set means buying two 2s, one 0 and one 7 in the same finish. Check the inflating method on each listing before you commit: helium fill needs a tank and floats for about a day, while the self-sealing straw valve versions hang on a wall and last for weeks. String lights and candles are battery or plug powered and rated for indoor use.</p>
<ul>
<li>40 inch foil number balloons, 0 to 9</li>
<li>Metallic gold and clear latex balloon mixes, with sticks</li>
<li>Confetti and star foil balloons</li>
<li>Warm white LED string lights</li>
<li>Flameless candles, tea lights and candle lanterns</li>
</ul>
<p>Tape test on a painted wall before hanging a balloon cluster - see the <a href="https://reewii.com/pages/wall-art-hanging-height">wall hanging height guide</a> for where the centre of a display should sit.</p>"""


def load_pool():
    p = os.path.join(DIST, "newyear-pool.json")
    if not os.path.exists(p):
        return {}
    return json.load(io.open(p, encoding="utf-8"))


POOL = load_pool()
PICKS = []


def pick(pattern, limit=1):
    got = 0
    for h, p in POOL.items():
        if got >= limit:
            break
        if re.search(pattern, p["title"], re.I):
            PICKS.append((h, p["id"], p["title"]))
            got += 1


if POOL:
    pick(r"Blue 2 Balloons, 40 Inch Large Foil Number")    # digit 2
    pick(r"40 Inch 0 Balloon 0-9")                        # digit 0
    pick(r"40 Inch 7 Balloon Number")                     # digit 7
    pick(r"122pcs Latex Balloons.*Metallic Gold")         # gold latex mix
    pick(r"12 Inch Confetti Balloons")
    pick(r"Balloon Sticks")
    pick(r"Star Spike Foil")
    pick(r"300 LED String Lights Outdoor Indoor, Warm White")
    pick(r"Flameless Candles Set of 9")
    pick(r"50-Pack Flameless Tea Lights|Flameless Candles, 100-Pack")
    pick(r"Wooden Candle Lantern")
    pick(r"Flameless Taper Candles with Remote Timer, Home Christmas|6 Pcs Flameless Taper Candles with Remote")

MUT_RENAME = """mutation($input: CollectionInput!){ collectionUpdate(input:$input){
  collection{ id handle title } userErrors{ field message } } }"""
MUT_DELETE = """mutation($input: CollectionDeleteInput!){ collectionDelete(input:$input){
  deletedCollectionId userErrors{ field message } } }"""
MUT_REDIRECT = """mutation($urlRedirect: UrlRedirectInput!){ urlRedirectCreate(urlRedirect:$urlRedirect){
  urlRedirect{ id path target } userErrors{ field message } } }"""
MUT_SET_PROD = """mutation($id:ID!, $ids:[ID!]!){ collectionAddProducts(id:$id, productIds:$ids){
  collection{ id productsCount{count} } userErrors{ field message } } }"""
MUT_DEL_PROD = """mutation($id:ID!, $ids:[ID!]!){ collectionRemoveProducts(id:$id, productIds:$ids){
  job{ id done } userErrors{ field message } } }"""


def main():
    log("=" * 60)
    log("RUN starting, apply=%s" % APPLY)

    # ---------- phase 0: preflight
    for old, new, title, desc, kw in RENAMES:
        a, b_ = col(old), col(new)
        log("preflight rename %-16s exists=%s -> %-20s free=%s" % (old, bool(a), new, b_ is None))
    for old, new, why in MERGES:
        a, b_ = col(old), col(new)
        log("preflight merge  %-36s exists=%s -> %-36s exists=%s  (%s)"
            % (old, bool(a), new, bool(b_), why))

    # ---------- phase 1: theme refs
    # template JSON escapes slashes ("\/collections\/x"), Liquid files do not
    for key, old_s, new_s in THEME_FIXES:
        v = rest_get(key)
        if v is None:
            log("THEME %-46s MISSING" % key); continue
        variants = [(old_s, new_s)]
        if "/" in old_s:
            variants.append((old_s.replace("/", "\\/"), new_s.replace("/", "\\/")))
        total = sum(v.count(a) for a, _ in variants)
        log("THEME %-46s refs=%d %s -> %s" % (key, total, old_s, new_s))
        if APPLY and total:
            for a, b in variants:
                v = v.replace(a, b)
            st, body = rest_put(key, v)
            back = rest_get(key) or ""
            left = sum(back.count(a) for a, _ in variants)
            present = sum(back.count(b) for _, b in variants)
            log("THEME put %s status=%s old_left=%d new_present=%d"
                % (key, st, left, present))

    # ---------- phase 2: renames
    for old, new, title, desc, kw in RENAMES:
        c = col(old)
        if not c:
            log("RENAME %-16s already gone" % old); continue
        log("RENAME %-16s(id %s) -> %s | title=%r" % (old, c["id"].split("/")[-1], new, title))
        if not APPLY:
            continue
        d = gql(MUT_REDIRECT, {"urlRedirect": {"path": "/collections/" + old,
                                               "target": "/collections/" + new}})
        errs = ((d.get("data") or {}).get("urlRedirectCreate") or {}).get("userErrors") or []
        log("  301 -> %s" % ("OK" if not errs else errs))
        d = gql(MUT_RENAME, {"input": {"id": c["id"], "handle": new, "title": title,
                                       "descriptionHtml": None,
                                       "seo": {"title": title + " | ReeWii", "description": desc}}})
        errs = ((d.get("data") or {}).get("collectionUpdate") or {}).get("userErrors") or []
        log("  rename -> %s" % ("OK" if not errs else errs))
        a, b_ = col(old), col(new)
        log("  verify: old_exists=%s new=%s" % (bool(a), (b_ or {}).get("handle")))

    # ---------- phase 3: merges
    for old, new, why in MERGES:
        c = col(old)
        if not c:
            log("MERGE %-36s already gone" % old); continue
        tgt = col(new)
        if not tgt:
            log("MERGE %-36s ABORT: target %s missing" % (old, new)); continue
        log("MERGE %-36s(%d items) -> %-36s(%d items)" %
            (old, c["productsCount"]["count"], new, tgt["productsCount"]["count"]))
        if not APPLY:
            continue
        d = gql(MUT_REDIRECT, {"urlRedirect": {"path": "/collections/" + old,
                                               "target": "/collections/" + new}})
        errs = ((d.get("data") or {}).get("urlRedirectCreate") or {}).get("userErrors") or []
        log("  301 -> %s" % ("OK" if not errs else errs))
        d = gql(MUT_DELETE, {"input": {"id": c["id"]}})
        errs = ((d.get("data") or {}).get("collectionDelete") or {}).get("userErrors") or []
        log("  delete -> %s" % ("OK" if not errs else errs))
        log("  verify: old_exists=%s" % bool(col(old)))

    # ---------- phase 3b: retitles
    for h, title in RETITLES:
        c = col(h)
        if not c:
            log("RETITLE %-36s MISSING" % h); continue
        if c["title"] == title:
            log("RETITLE %-36s already %r" % (h, title)); continue
        log("RETITLE %-36s %r -> %r" % (h, c["title"], title))
        if APPLY:
            d = gql(MUT_RENAME, {"input": {"id": c["id"], "title": title}})
            errs = ((d.get("data") or {}).get("collectionUpdate") or {}).get("userErrors") or []
            log("  -> %s" % ("OK" if not errs else errs))

    # ---------- phase 4: new year rebuild
    ny = col("new-year-2027")
    if not ny:
        log("NEWYEAR collection missing"); return
    log("NEWYEAR current %d items; picked %d replacements" % (ny["productsCount"]["count"], len(PICKS)))
    for h, pid, t in PICKS:
        log("   + %-70s %s" % (t[:70], h))
    if not APPLY:
        return

    # remove the 29 thanksgiving items
    d = gql("""query($id:ID!){ collection(id:$id){ products(first:100){ nodes{ id title } } } }""",
            {"id": ny["id"]})
    old_ids = [n["id"] for n in d["data"]["collection"]["products"]["nodes"]]
    if old_ids:
        d = gql(MUT_DEL_PROD, {"id": ny["id"], "ids": old_ids})
        errs = ((d.get("data") or {}).get("collectionRemoveProducts") or {}).get("userErrors") or []
        log("  removed %d old products -> %s" % (len(old_ids), "OK" if not errs else errs))
        time.sleep(2)
    if PICKS:
        d = gql(MUT_SET_PROD, {"id": ny["id"], "ids": [p[1] for p in PICKS]})
        errs = ((d.get("data") or {}).get("collectionAddProducts") or {}).get("userErrors") or []
        log("  added %d new products -> %s" % (len(PICKS), "OK" if not errs else errs))
    # copy
    seo_t, seo_d = NEWYEAR_SEO
    d = gql(MUT_RENAME, {"input": {"id": ny["id"], "title": "New Year 2027",
                                   "descriptionHtml": NEWYEAR_HTML,
                                   "seo": {"title": seo_t, "description": seo_d}}})
    errs = ((d.get("data") or {}).get("collectionUpdate") or {}).get("userErrors") or []
    log("  copy -> %s" % ("OK" if not errs else errs))
    time.sleep(1)
    c = col("new-year-2027")
    log("NEWYEAR verify: %d items, title=%r" % (c["productsCount"]["count"], c["title"]))

    d = gql("""query($id:ID!){ collection(id:$id){ products(first:30){ nodes{ title } } } }""",
            {"id": ny["id"]})
    for n in d["data"]["collection"]["products"]["nodes"]:
        log("   now: " + n["title"][:80])


if __name__ == "__main__":
    main()
