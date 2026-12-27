# -*- coding: utf-8 -*-
"""Batch 13: hand-written copy for 12 template-body collections."""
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
"storage-cabinets-and-lockers-kitchen": """<p>Freestanding storage that builds a pantry without a renovation. Models include a full-height pantry cabinet with adjustable shelves, a foyer cabinet that works as a narrow kitchen island, a wengue melamine unit with two doors and a drawer, and a white and natural oak cabinet with two doors and three shelves. Check the depth against your kitchen run: a 16-inch cabinet tucks into a corridor, a 20-inch one blocks a walkway. Anchor anything over 60 inches tall, especially on tile.</p>""",

"blankets-and-throws-electric": """<p>Heated bedding, from throw size to queen. The group runs from a 60x70 inch heated throw in green and a 460 GSM faux-fur blanket to a 72x84 flannel that covers a queen, plus a 7-pound weighted heating pad at 24x29 for shoulders and lower back. All models are ETL-listed with auto shut-off, usually after three hours. Never double a heated blanket over itself or tuck the wired section under the mattress, and unplug before washing even on a machine-washable setting.</p>""",

"artificial-plants-and-trees-greenery": """<p>Stems, vines and bulk greenery for arranging. The lineup includes 135-piece mixed eucalyptus stems for filling a large vase or a floral wall, two-strand 72-inch silk vine garlands in burgundy, four 36-inch nandina berry stems, five-piece faux hanging plant sets, and loose fall leaves for tabletop scatter. Bulk stems need a container with weight at the bottom; a tall vase of 135 stems will tip without sand or marbles. Bend each stem before arranging so the bundle does not read as one solid block.</p>""",

"storage-cabinets-and-lockers-wall": """<p>Wall-mounted cabinets for kitchens, laundry rooms and garages. Options include two-door cabinets in white and light oak, a white unit with open shelf storage, and grey shaker cabinets in solid wood at 18, 24, 27 and 30 inches wide with a matte hand-sprayed finish. Wall cabinets carry real weight once loaded, so fix into studs or use a cleat; hollow drywall anchors will not hold a shelf of cans. Check the door swing against the ceiling and any nearby window trim before mounting.</p>""",

"planters-and-pots": """<p>Containers for the porch, the sill and the raised bed. The group includes a classic urn planter in plastic that assembles without tools, a 17.3-inch rectangular wooden box, a 6x3x1 foot galvanized raised garden bed, a textured ceramic bowl at 13.4 by 6.1 by 4.7 inches, and three-piece metal elevated planter stands with fabric liners. Drainage decides survival: drill or check for a hole before planting, and set a saucer under indoor pots so water does not stain the floor.</p>""",

"baskets-bins-and-chests": """<p>Lidded and lift-top storage, in every material from seagrass to faux leather. There is a small wicker basket with a curved-edge lid for shelves, a 30-inch farmhouse storage chest with a safety hinge that holds the lid open, a wall-mounted bamboo toilet cabinet, a faux leather five-drawer chest and a wire-brushed white chest on ball-bearing glides. Measure the lid clearance before placing a lift-top chest: a 30-inch chest needs about 20 inches of open air above it.</p>""",

"trundle-beds": """<p>Daybeds and trundles, mostly twin over twin. The group covers a natural pine trundle frame in twin and full, farmhouse and Victorian metal daybeds with a pull-out trundle in copper or black, a ribbed corduroy upholstered daybed with a trundle, and a grey two-drawer daybed with an extension. Check the second mattress thickness: most trundles clear 8 to 10 inches, and a 12-inch mattress will not slide under. Leave 30 inches in front of the pull-out side.</p>""",

"bar-and-bistro-tables": """<p>Counter-height and pub tables, including the folding kind. There is a six-foot portable bar top riser with a skirt for events, a 24-inch round table with a gas-spring lift that adjusts from counter to bar height, a 55-inch farmhouse pub table in rustic brown and a 23.7-inch round black pub table at 39 inches tall. Match stools to the surface: a 36-inch counter wants a 24-inch seat, a 42-inch bar wants 30. Gas-lift tables need a level floor to lock reliably.</p>""",

"diffusers-and-oils": """<p>Scent delivery rather than candles. The group includes a dimmable candle warmer lamp with a timer in a snowflake pattern, four-pack scented wax melts in gunpowder, oak barrel and dark and stormy blends, and an HVAC in-line scent diffuser rated for 3,500 square feet in black or white. The HVAC unit ties into a duct run and needs a technician unless you are comfortable cutting in. Wax melts go in a warmer, never a pot, and a lamp warmer holds scent longer than a tea light at lower heat.</p>""",

"dried-and-preserved-flowers": """<p>Dried and preserved botanicals sold by weight and by kit. Offerings include a half pound of natural dried lavender buds in bulk, 110 pieces of pressed fall flowers and leaves in orange for craft and resin work, and a 12-kind dried flower set for arranging. Bulk lavender is for sachets, pillows and bath blends as much as vases. Keep dried stems out of humid rooms and direct sun; colour fades within a season, and pressed pieces curl if left uncovered.</p>""",

"bedroom-mattresses-and-bases": """<p>The layer under the mattress. Adjustable bases appear as a P2 model in twin long, queen and king with massage, USB ports and an LED night light, plus a Model 3 base, alongside metal mattress foundations, box springs and air mattresses. Adjustable bases need a zero-clearance or platform setup, or legs that fit your frame. Measure the wall behind the head: a base that articulates pushes the mattress back several inches when raised, which dents drywall without a gap.</p>""",

"balloons-letter": """<p>Foil letters and banners, filled with air or helium. Sets include a 14-inch 3D Happy Birthday letter banner in plaid, rainbow and colourful prints, single 40-inch letters across the alphabet for spelling a name, and large mylar letters such as a pastel pink H. Air-filled letters stay up for weeks on a wall; helium versions float a day or two. Spell the name before inflating, since foil letters cannot be deflated and reused cleanly once the valve is sealed.</p>""",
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
io.open(BASE + r"\dist\template_rewrite_plan13.json", "w", encoding="utf-8").write(
    json.dumps(plan, ensure_ascii=False, indent=1))
