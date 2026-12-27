# -*- coding: utf-8 -*-
"""Batch 7: body copy for 18 thin collections whose product mix matches the collection name."""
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
"traditional-home-furniture": """<p>Traditional shapes in dark woods: sleigh and panel beds, platform beds with drawers built into the base, tufted faux-leather headboards and footboards, and a storage cabinet with a mirrored door. Most frames come in brown cherry or espresso with carved posts and rolled ends, and the drawer bases ride on metal glides. Measure the room before choosing a sleigh bed: the rolled footboard adds four to six inches of depth compared with a straight panel frame, which matters in a twelve-foot bedroom.</p>""",

"traditional-kitchen-furniture": """<p>Formal dining tables with the extensions built in. The group includes a rich wood rectangular table, a traditional one-piece table with a separate extension leaf, a silver-finish table with a glass insert, and a two-tone cherry and gray counter-height piece with drawers. Benches carry the same finishes. Extension leaves add a foot or more to the top, so measure the room with the leaf in before you buy: a table that seats eight comfortably in a formal room will block a walkway at six feet wide.</p>""",

"industrial-bedroom-furniture": """<p>Bedroom pieces in two-tone brown and black with exposed hardware. Nightstands come as pairs, pier or tower styles, and open-shelf versions in black and antique oak, with two-drawer bedside tables alongside. Beds include an LED headboard queen and several bunk frames, and a dresser rounds out the case goods. The open-shelf nightstand is the piece to think about first: it holds a lamp and a book but nothing you would rather hide, so pair it with a drawer unit if clutter is a concern.</p>""",

"industrial-kitchen-furniture": """<p>Tables with live edges and metal frames. The lineup covers a solid acacia live-edge top in natural stain, a round table in natural wood with gunmetal legs, counter-height versions in light gray and in brown wood with a sintered stone top, plus benches, carts and a couple of plug-in cage pendants. Sintered stone resists heat and staining better than veneer, which is why it shows up on the counter-height models. Check the leg spread against your chair depth before ordering stools.</p>""",

"minimalist-bedroom-furniture": """<p>Small-scale case goods sold in pairs. The Texas, Lund, Tallinn and Hampton sets pair two nightstands or two dressers, sized for rooms where a full bedroom suite will not fit, with a natural wood ellipse wall mirror at 23.62 inches to finish the wall above. Drawers run on metal glides with recessed handles, so nothing protrudes into a narrow walkway. Measure the gap beside the bed before ordering a pair: two 20-inch nightstands need about four feet of wall, and a queen frame leaves less than you think.</p>""",

"minimalist-living-room-furniture": """<p>Low, modular seating and quiet lighting. Sofas come as U-shaped and compressed modular sectionals with wide armrests and throw pillows, arranged in modules you can reorder when the room changes. Lighting is deliberately plain: a wood-trim LED flush mount ceiling light and a two-pack of 28-inch LED wall sconces, both dimmable. A dressing stool in white sits at the edge of the group. Check the doorway width before a sectional ships: a U-shape arrives in modules, but each module still needs to clear the stair turn.</p>""",

"minimalist-dining-room-furniture": """<p>Dining sets rather than single pieces. The group includes a three-piece table and chair set, a seven-piece Windsor-style set in rubber wood with upholstered seats, a 42-inch round table in brown wood grain, and a minimalist chair on an iron frame sold on its own. Tops are plain, legs are straight, and the finish stays close to the wood. Windsor backs need about six inches of pull-out space behind the chair, so measure from the table edge to the wall before choosing a seven-piece set over a bench.</p>""",

"minimalist-home-furniture": """<p>Storage and beds with nothing extra on them. A five-drawer file cabinet in a Nordic finish, a white high-leg tilt-out shoe cabinet, a full-size metal canopy bed, a king upholstered frame in circle-yarn fabric and a queen solid wood platform bed. The canopy frame is the one to plan around: it reaches roughly seven feet at the post, which rules out most ceiling fans and low sloped ceilings. The tilt-out shoe cabinet needs about fourteen inches of clearance in front to swing open.</p>""",

"minimalist-kitchen-furniture": """<p>Dining tables for small kitchens, mostly under 48 inches. The Lily circular table stands free, a 47-inch MDF top sits on black metal legs, a 38.5-inch square glass top rests on a single column base, and an expandable model with storage seats six to ten when open. A black imitation-marble glass top covers the last of them. With a pedestal or single-column base, measure knee space rather than leg room: guests on the ends lose a few inches of foot clearance compared with four straight legs.</p>""",

"appliance-juicers-ice-makers": """<p>Two appliance families in one aisle: pressing and freezing. Juicers cover electric models for citrus and produce, and ice makers run from a countertop nugget machine at 35 pounds a day to commercial units rated 80, 100 and 132 pounds per 24 hours, several with built-in storage bins. Ice cream makers appear as a 1.5-quart frozen-bowl model, a two-quart attachment for stand mixers and pint containers for storing the results. Commercial ice makers need a dedicated drain and a standard 120V circuit; check both before ordering.</p>""",

"appliance-specialty": """<p>The countertop machines that do not fit a tidy category: espresso brewers, four-liter water distillers, a 750-watt ice cream blender, a 20-ounce iced tea and coffee maker with a reusable filter, a portable countertop dishwasher with a 1.6-gallon tank and five wash programs, and a mason jar vacuum sealer. Most are plug-in units that sit under a cabinet, so check the height with the lid or hopper open. The distiller needs a level surface and roughly four hours per batch; the dishwasher needs its drain hose above the sink trap.</p>""",

"mixers": """<p>Stand mixers, the beaters that go in them, and the bottles that shake drinks. The bowl-lift and tilt-head machines include a 4.5-quart classic and a five-quart Artisan, and the accessory wall covers flex-edge beaters, baking beaters and mixer attachments sized to those bowls. Handheld milk frothers and USB-rechargeable protein shaker bottles fill the rest. Match the attachment to the bowl series before ordering: a beater built for a 4.5-quart tilt-head will not seat on a five-quart bowl-lift shaft, even though the diameters look close.</p>""",

"ice-makers": """<p>Ice, in the volumes people actually use. Countertop nugget machines produce around 35 pounds a day for household use, while commercial units are rated 80, 100 and 132 pounds per 24 hours, several with stainless worktops and storage bins holding 13 to 30 pounds. A handful of manual fruit presses sit in the same group. Residential machines need a counter footprint of roughly a foot and a half square plus clearance at the vent; commercial models also need a gravity drain, and a standard 120V circuit will not carry the largest of them.</p>""",

"holiday-occ-halloween": """<p>Small Halloween accents for the door and the ceiling. Wreath sashes in Boo lettering and pumpkin embroidery run about 54 inches and tie onto an existing wreath form, clear zippered wreath bags store them off season, and magnetic fluorescent light covers turn a standard ceiling panel into a bloody-hand print. Gift bags and a light-storage set sit in the same group. Measure the ceiling panel before ordering a cover: they are cut for standard two-by-four troffers, and a newer LED panel will not hold the magnets.</p>""",

"advent-calendars": """<p>Advent counted in candleholders rather than chocolate. The group includes a 14.57-inch advent wreath holder, a nativity scene centerpiece in gold tone, a holy family candle holder, ten metal candle stakes with spike inserts for the yard, and a 24-day mini brick ornament calendar with 24 designs to build. Standard advent wreaths take four candles plus a center Christ candle, so buy five. Check the cup diameter against your candles: most holders take a 2-inch base, and tapered tapers will lean.</p>""",

"fall-flameless-candles": """<p>Battery light for the fall table, with no wax to watch. Tea lights come in packs from 12 to 200, flickering and warm white, rated around 100 hours on a set of cells, and rechargeable versions ship with a charging base and remote timer. Pillar sets of six use a climbing-flame effect behind a wax-look shell, and a four-piece pumpkin set adds the seasonal silhouette. Keep the remote paired per set: these candles run on a shared 433MHz band, so two remotes in one house will talk to both sets.</p>""",

"fall-decor-over-50": """<p>The higher end of the fall assortment, grouped by spend rather than by type. Dried stems dominate: a 160-piece mix of eucalyptus and lavender for wall hanging or a tall vase, and a 500-stem pampas bouquet for a floor arrangement. Lighted trees cover a five-foot black Halloween tree with 200 LED lights and a five-foot fall tinsel maple with 50. Gift baskets for women and care packages round out the group. Dried stems shed for the first week, so shake them outdoors and seal the vase with clear spray.</p>""",

"rustic-small-space-furniture": """<p>A short list for kitchens without room for an island run. The centerpiece is a 45-inch stationary island in solid rubber wood with a butcher-block top, sold alone or as a three-piece set with seating; a two-piece counter-height stool set carries the same rustic finish. Nothing here rolls, so plan the position before assembly. A 45-inch island needs about 36 inches of clear walkway on the working side; below that, a cart you can push aside is the better choice.</p>""",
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
                 "existing_len": len(re.sub(r"<[^>]+>", "", c["descriptionHtml"] or "")),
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
    time.sleep(0.25)

print("written:", ok, "errors:", err)
for p in plan:
    print("   %-42s %3d words (was %3d chars)" % (p["handle"], p["words"], p["existing_len"]))
io.open(BASE + r"\dist\thin_collection_copy_plan7.json", "w", encoding="utf-8").write(
    json.dumps(plan, ensure_ascii=False, indent=1))
