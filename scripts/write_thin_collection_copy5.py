# -*- coding: utf-8 -*-
"""Batch 5: hand-written body copy for 11 thin collections, written then read back."""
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
"new-in": """<p>The newest additions to the ReeWii warehouse, refreshed as stock lands. Right now the front of the shelf is furniture: wall-mount and freestanding bathroom vanities, farmhouse hall trees with a storage bench, upholstered dining chairs, nightstands with wood tops, lifting storage bed frames and interior doors, mixed in with seasonal decor and the occasional odd find. Because this page is a running feed rather than a curated edit, sizes and finishes change quickly. If something you saw last week has moved, the category pages below hold the full range in that line.</p>""",

"kitchen-fixtures": """<p>Pull-down kitchen faucets, and only faucets. The lineup covers single-handle models in stainless steel and solid brass, high-arc and commercial-style necks with a 360-degree swivel spout, plus a Victorian profile with a more traditional body. Spray heads pull out on a hose and dock back magnetically on most models, which matters if you rinse large pots daily. Check the deck thickness and hole count on your sink before ordering: a single-hole faucet needs a deck plate to cover a three-hole drilling, and a high-arc neck needs clearance for the handle to swing.</p>""",

"baking-mats-pans": """<p>The flat things that go under dough: parchment, sheets and pans. Parchment comes precut to fit standard pans (9x13, 12x16 half sheet, 9-inch rounds) in packs of 100 to 220, plus round liners sized for air fryer baskets. Metal runs from a three-piece nonstick carbon steel cookie sheet set and USA-made aluminum half sheets to a 9-inch springform with a removable base and 12-cup silicone muffin molds. Small tools round it out: piping bags with tips, scrapers, a leakproof cheesecake pan. Match the liner to the pan's inner measurement, not its outer rim.</p>""",

"small-kitchen-appliances": """<p>Countertop machines that do one job well. The range covers 4.5-quart tilt-head stand mixers, 9-quart air fryers with seven presets up to 450F, 1.7-liter electric kettles with auto shut-off, single-serve and two-way programmable coffee makers, milk frothers, a cordless wine opener, a silicone popcorn popper, a mug warmer and a mason jar vacuum sealer. Most draw under 1,500 watts, so a standard kitchen circuit handles one at a time. Measure the space between your upper cabinets and the counter before buying: air fryers and stand mixers need clearance above the lid or head to open.</p>""",

"drinkware-glassware": """<p>Bottles for the day and glass for the table. Insulated stainless bottles run 32 and 64 ounces with straw lids or magnetic caps, holding cold drinks for up to 48 hours on the larger size; kids' bottles come at 15 ounces with a bite-and-sip spout and a leakproof lid. On the glass side there are 18-ounce tumblers with straw and lid for iced coffee and a set of four 9.5-ounce spinning whiskey glasses in a gift box. Check the lid thread and mouth width if you are matching a bottle to a car cup holder or a filter.</p>""",

"candle-lamps": """<p>Light that behaves like a candle, and candles for when the power is out. Warmer lamps use a bulb under a glass shade to melt wax from above, with built-in timers and height-adjustable poles so the heat reaches the jar evenly; electric window candles on brass-plated bases give the same glow without a flame. For outages there are 36-hour soy and paraffin emergency candles, 4-ounce jar candles and 18-hour three-wick tins. Keep a warmer lamp on a flat, heat-safe surface and leave clearance around the shade, since the glass gets hot enough to soften wax.</p>""",

"holiday-for-organizers": """<p>For the person who labels the boxes. This set is storage built around December: ornament boxes with adjustable dividers that hold a full collection without crushing finials, wreath bags that fold in half and come sized for 24, 26 and 30 inch wreaths, light reels and holders that keep strands from knotting, plus gift wrap storage, bows, ribbon and the small clips that hold mini lights to a gutter or sill. Measure the shelf before choosing a wreath bag: a folded bag sits about half its open diameter, which decides whether it fits a closet shelf or needs the garage.</p>""",

"holiday-for-host": """<p>Gifts for the friend who always has people over. The heavy pieces are bar and serving carts on casters, sideboards and buffets with wine storage built in, and tall cabinets with glass doors and stemware racks; the lighter end covers guest napkins, tableware sets that serve 20 and a twelve-bottle wine rack cabinet. Most of these ship flat and need an hour with a screwdriver, so check the doorway and stair width against the assembled dimensions before the party, not after. Glass-door cabinets arrive with the panes fitted, which makes them heavier than the carton suggests.</p>""",

"holiday-for-her": """<p>Gift ideas that lean toward the dressing table and the front door. Jewelry storage shows up as a leather telephone-shaped box and mylar pouches with clear windows, alongside LED vanity mirrors, wall-mount bathroom mirrors and a vanity cabinet without a sink for a smaller bath. Wreath sashes in satin and burlap cover the porch in every season, and a wrapping paper roll holder keeps the rolls upright while you work. For mirrors, measure the wall and the stud spacing first: an 118-inch LED mirror needs blocking behind the drywall, not just anchors.</p>""",

"holiday-for-him": """<p>Built around the home bar, the pantry and the dresser. Fluted liquor and coffee bar cabinets come with wine racks and hanging stemware holders, ranging from a 28-inch unit with eight bottle grids to a 78-inch tall cabinet with glass doors; there are also counter-height tables with a wine rack and open shelf, a farmhouse pantry cabinet with LED lighting and a dresser with slatted drawer fronts. Check ceiling height and door swing before ordering a tall cabinet, and confirm the bottle grid fits the diameter of the bottles you actually buy.</p>""",

"party-packs": """<p>Party supplies sold as sets rather than singles. Birthday kits bundle a crown, sash and pin, theme tableware runs from a 120-piece princess castle set serving 20 to a 150-piece gothic set for Halloween, and goodie cups come 24 to a pack with lids and straws. There are balloon packs, mini party hats for favors, witch hats for porch decor and a trunk-or-treat car kit. Count guests before ordering: most tableware sets are sized to a fixed number of servings, and a second pack rarely matches the same print once a season sells through.</p>""",
}


def words(html):
    return len(re.sub(r"<[^>]+>", " ", html).split())


H = """query($h:String!){ collectionByHandle(handle:$h){ id title descriptionHtml } }"""
MU = """mutation($m:[MetafieldsSetInput!]!){
  metafieldsSet(metafields:$m){ metafields{key value} userErrors{field message} } }"""
UPD = """mutation($input:CollectionInput!){ collectionUpdate(input:$input){
  collection{ id handle descriptionHtml } userErrors{field message} } }"""

plan, ok, err = [], 0, 0
for h, html in COPY.items():
    c = gql(H, {"h": h})["data"]["collectionByHandle"]
    if not c:
        print("  MISSING", h); continue
    w = words(html)
    plan.append({"handle": h, "id": c["id"], "title": c["title"], "words": w,
                 "existing_len": len(re.sub(r"<[^>]+>", "", c["descriptionHtml"] or "")),
                 "descriptionHtml": html})
    try:
        r = gql(UPD, {"input": {"id": c["id"], "descriptionHtml": html}})
        ue = r["data"]["collectionUpdate"]["userErrors"]
    except RuntimeError as e:
        ue = [{"message": str(e)[:90]}]
        r = {}
    if ue:
        # new-style collections reject the legacy mutation -> metafield route is not used for body,
        # so report instead of silently dropping the copy
        print("  UPD-FAIL", h, json.dumps(ue)[:120])
        err += 1
        continue
    got = (r.get("data", {}).get("collectionUpdate", {}).get("collection", {}) or {}).get("descriptionHtml", "")
    if got.strip() != html.strip():
        print("  READBACK-DIFF", h, len(got), len(html)); err += 1
    else:
        ok += 1
    time.sleep(0.25)

print("written:", ok, "errors:", err)
for p in plan:
    print("   %-28s %3d words (was %3d chars)" % (p["handle"], p["words"], p["existing_len"]))
io.open(BASE + r"\dist\thin_collection_copy_plan5.json", "w", encoding="utf-8").write(
    json.dumps(plan, ensure_ascii=False, indent=1))
