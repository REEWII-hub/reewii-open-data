# -*- coding: utf-8 -*-
"""Batch 8: replace template boilerplate on 9 highest-SKU hub collections with hand-written copy."""
import io, json, re, time
import rwsock

BASE = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data"
env = dict(l.strip().split("=", 1) for l in
           io.open(BASE + r"\..\reewii-seo\.env", encoding="utf-8-sig").read().splitlines()
           if "=" in l and not l.strip().startswith("#"))
SHOP = env["SHOPIFY_SHOP"].replace(".myshopify.com", "") + ".myshopify.com"
VER = env["SHOPIFY_API_VERSION"]

import urllib.request, urllib.parse
body = urllib.parse.urlencode({"grant_type": "client_credentials",
                               "client_id": env["SHOPIFY_CLIENT_ID"],
                               "client_secret": env["SHOPIFY_CLIENT_SECRET"]}).encode()
req = urllib.request.Request("https://%s/admin/oauth/access_token" % SHOP, data=body)
TOK = json.loads(urllib.request.urlopen(req, timeout=30).read())["access_token"]


def gql(q, v=None):
    payload = json.dumps({"query": q, "variables": v or {}}).encode()
    req = urllib.request.Request("https://%s/admin/api/%s/graphql.json" % (SHOP, VER), data=payload,
                                 headers={"X-Shopify-Access-Token": TOK,
                                          "Content-Type": "application/json"})
    r = json.loads(urllib.request.urlopen(req, timeout=60).read())
    if "errors" in r:
        raise RuntimeError(json.dumps(r["errors"])[:300])
    return r


COPY = {
"sale": """<p>Markdown inventory pulled from across the warehouse rather than one category, so the mix changes week to week and an item that sells out rarely restocks. Right now it skews toward dining and storage: trestle and trestle-style tables, a walnut top over ceramic, a faceted pedestal in white oak veneer, wall cabinets with sliding doors, a bunk bed with drawers and a woven bar stool set. Read the size and finish on each listing before ordering, since clearance pieces are single-run and a matching second unit is often already gone.</p>""",

"shop-bedroom": """<p>A working list of bedroom pieces rather than a curated suite. Bunk beds with storage drawers, farmhouse nightstand pairs with charging stations, a tall black dresser with eight fabric drawers, a walnut nightstand on a glass-topped drawer, platform frames with velvet headboards and under-bed storage, plus small-space fixes like a clip-on bamboo bedside shelf that hooks over a bunk rail and a travel jewelry case. Measure the wall between the bed and the door first: a dresser over 30 inches wide will block a 30-inch clearance path.</p>""",

"bedding-and-textiles": """<p>Layers you plug in, stack and wrap up in. Electric blankets come ETL-listed with auto shut-off, from a 460 GSM faux-fur throw to a 72x84 flannel that covers a queen; there are also 7-pound weighted heating pads at 24x29 for shoulders and lower backs, 5-pound weighted blankets at 41x60, and hooded wearable blankets sized for kids. Heating elements need a flat surface and should not be doubled over, and a weighted throw sized for one person will not cover two without sliding.</p>""",

"bedroom-beds-and-bed-frames": """<p>Frames first, headboards second. The group covers a bunk with built-in drawers, a platform frame with a velvet upholstered headboard and under-bed storage, a twin with drawers and LED lighting built into the rail, a pink fleece LED headboard model, a 14-inch metal platform with lights, and a queen upholstered frame with soft foam wrapped on all four sides. Check the mattress height you plan to use: a 14-inch platform leaves room for 12 inches of storage, a 10-inch frame leaves about half that.</p>""",

"living-room-sofas-and-sectionals": """<p>Seating that converts rather than matches. The list runs from a 79-inch memory-foam sofa bed and a 78.8-inch convertible futon to a boneless couch on a sand-weighted base, a 61.5-inch L-shaped modular cloud sectional, a reclining loveseat with a console, and leather-look slipcovers cut for four-seater sofas. Boneless and modular pieces arrive compressed or in boxes, so measure the door and the stair turn before ordering. On convertibles, check the sleeping length, since a 79-inch sofa bed sleeps shorter than a standard mattress.</p>""",

"bedding-and-textiles-pillows-and-cushions": """<p>Pillowcases by the pack and the accent cushions that sit on top. Cases come in 20x26 standard size in packs of two, four, six, eight and ten, brushed microfiber with envelope closures, priced for swapping out a whole set at once. Rounding it out are indoor and outdoor rocking-chair cushions sized for Adirondack frames and a 15.7-inch daisy-shaped throw pillow. Match the case depth to your pillow loft: a 20x26 case fits a standard pillow up to about 20 ounces of fill, and a high-loft pillow will strain the closure.</p>""",

"party-and-celebration-banners-and-photo-props": """<p>The paper side of a party: what hangs, what people hold, and what goes behind them. Banners include a five-pack of papel picado running 90 feet, foil fringe curtains at 3.3 by 9.9 feet, glitter letter banners and a Christmas garland, while photo props cover 24 double-sided PVC signs, a 100-piece prop money pack and convertible-car cutouts. Fringe curtains are one-use unless you tape the top edge before hanging, and papel picado tears at the string holes if pulled tight, so hang it with slack.</p>""",

"lighting-string-and-led-lights": """<p>String, strip and stake lights for indoors and out. Solar fairy lights run 80 feet across two strands at 240 LEDs, battery sets give 33 feet and 100 color-changing LEDs on a remote, and outdoor models are app-controlled and rated IP65 for rain. There are also linkable plug-in strings, a nine-foot fall garland with 50 incandescent bulbs, and Christmas light boxes with app control. Count your outlets before choosing plug-in over solar: linked runs are limited by the adapter's wattage, usually three to five strands.</p>""",

"outdoor-and-garden": """<p>Water and light for the yard. The core of this group is resin and fiberglass fountains with built-in LED lighting, from a 23.6-inch tree-stump waterfall to a 47.24-inch cascading piece with a realistic stone texture and a bear-and-waterfall design at 39 inches. Garden lanterns, a pendant light and a propane tank cover sit alongside. All of these need a level, frost-free base and a nearby outdoor outlet unless they are solar; drain the basin before the first freeze, since trapped water cracks resin.</p>""",
}


def words(html):
    return len(re.sub(r"<[^>]+>", " ", html).split())


H = """query($h:String!){ collectionByHandle(handle:$h){ id title descriptionHtml } }"""
UPD = """mutation($input:CollectionInput!){ collectionUpdate(input:$input){
  collection{ id handle descriptionHtml } userErrors{field message} } }"""

plan, ok, err = [], 0, 0
for h, html in COPY.items():
    c = gql(H, {"h": h})["data"]["collectionByHandle"]
    if not c:
        print("  MISSING", h); err += 1; continue
    plan.append({"handle": h, "id": c["id"], "title": c["title"], "words": words(html),
                 "old_words": len(re.sub(r"<[^>]+>", " ", c["descriptionHtml"] or "").split()),
                 "descriptionHtml": html})
    try:
        r = gql(UPD, {"input": {"id": c["id"], "descriptionHtml": html}})
        ue = r["data"]["collectionUpdate"]["userErrors"]
    except RuntimeError as e:
        print("  UPD-FAIL", h, str(e)[:110]); err += 1; continue
    if ue:
        print("  UPD-FAIL", h, json.dumps(ue)[:110]); err += 1; continue
    got = (r["data"]["collectionUpdate"]["collection"] or {}).get("descriptionHtml", "")
    if got.strip() != html.strip():
        print("  READBACK-DIFF", h, len(got), len(html)); err += 1
    else:
        ok += 1
    time.sleep(0.3)

print("written:", ok, "errors:", err)
for p in plan:
    print("   %-46s %3d words (template was %3d)" % (p["handle"], p["words"], p["old_words"]))
io.open(BASE + r"\dist\template_rewrite_plan8.json", "w", encoding="utf-8").write(
    json.dumps(plan, ensure_ascii=False, indent=1))
