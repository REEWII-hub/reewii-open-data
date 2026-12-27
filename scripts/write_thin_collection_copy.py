# -*- coding: utf-8 -*-
"""Hand-written collection intros for thin collections, grounded in each collection's real items.

Only collections whose actual contents are coherent get copy. leather-sofas / velvet-sofas are
skipped on purpose: their contents are mostly slipcovers and sleeper sofas, so a "leather sofa"
intro would describe products that are not on the page.
Usage: python write_thin_collection_copy.py [--apply]
"""
import http.client, io, json, ssl, sys

ROOT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat"
OUT = ROOT + r"\reewii-open-data\dist"
APPLY = "--apply" in sys.argv

env = {}
for l in io.open(ROOT + r"\reewii-seo\.env", encoding="utf-8-sig").read().splitlines():
    if "=" in l:
        k, v = l.split("=", 1); env[k.strip()] = v.strip().strip('"')
SHOP = env["SHOPIFY_SHOP"].replace(".myshopify.com", "") + ".myshopify.com"
API = env["SHOPIFY_API_VERSION"]
CTX = ssl.create_default_context(); CTX.check_hostname = False; CTX.verify_mode = ssl.CERT_NONE
import rwsock; C = rwsock.connect(SHOP, CTX)
b = ("grant_type=client_credentials&client_id=%s&client_secret=%s"
     % (env["SHOPIFY_CLIENT_ID"], env["SHOPIFY_CLIENT_SECRET"])).encode()
C.request("POST", "/admin/oauth/access_token", body=b,
          headers={"Content-Type": "application/x-www-form-urlencoded"})
tok = json.loads(C.getresponse().read().decode())["access_token"]
H = {"X-Shopify-Access-Token": tok, "Content-Type": "application/json"}


def gql(q, v):
    C.request("POST", "/admin/api/%s/graphql.json" % API, headers=H,
              body=json.dumps({"query": q, "variables": v}))
    return json.loads(C.getresponse().read().decode())


COPY = {
"fabric-sofas": """Fabric sofas here lean modular and low: cloud-style sectionals with movable ottomans, boneless sofas with a sand-weighted base, and convertible futons that fold flat for guests. Piece counts run from a single two-seat futon to a 148-inch sectional with two ottomans, so one page covers a studio and a family room. Upholstery is mostly chenille and soft woven fabric in cream, beige and grey. Check seat depth and door width before ordering a deep sectional - the low, deep seat is why people buy it, and also why it will not come up a narrow stairwell.""",

"faux-leather-sofa": """Faux leather in this collection comes in two shapes: rolled-arm loveseats and accent chairs around 66 and 36 inches, and full three-seat couches at 70, 74 and 80 inches. Finishes are brown, black and royal blue over a solid wood frame, with the rolled arm and stitched seam doing most of the styling. The loveseat is the size that fits a small living room or a reception area; the 80-inch three-seater is the one to measure a wall for. All of it wipes clean with a damp cloth, which is the practical argument for faux leather in a house with pets.""",

"sofa-slipcovers": """Sorted by what the cover has to fit: one-piece stretch covers for a standard couch, two- and three-piece sets for T-cushion sofas, split covers for recliners, and leather-look covers for a couch whose upholstery has given up. Fabric splits into velvet plush, spandex and a waterproof woven line - the waterproof one is for recliners and households with dogs. Sizing runs from a single armchair to a four-seat oversized sofa, with the back width and seat depth range listed on each product. Measure the widest point of the back rather than the seat, and check whether your cushions are attached or loose before choosing a piece count.""",

"bar-serving-carts": """Two families share this page: indoor bar carts and outdoor kitchen carts. The bar carts are three-tier units on casters, with glass, marble or rustic wood shelves, sized between 35 and 44 inches wide to hold bottles, glasses and an ice bucket. The kitchen carts are the heavier builds - solid wood bodies with a stainless steel work top, a spice rack and a towel bar, rated for patio use. A charcuterie cart with a foldable top sits between the two. Match the caster type to the floor you will roll it across, and the top material to whether the cart can stay outside.""",

"bar-cabinets": """Built around one question: where the coffee machine, the mini fridge and the bottles all go. The coffee bar cabinets run 40 to 55 inches wide with a dedicated fridge bay, a power outlet and USB charging in the back panel, in fluted or plain fronts and a marble-look top. The corner units take the dead angle instead - narrow towers with a wine rack, glass hangers and interior LED. Measure the fridge before the cabinet: bay depth decides whether the whole thing works, and the outlet needs a wall socket within reach of the back panel.""",

"wine-cabinets": """Corner-first storage. Towers around 18.5 inches wide fit an angle, with five-tier units, LED lighting, a 360-degree rotating wine tower in retro white or brown, and a U-shaped bar unit with a fridge bay and a four-tier bottle rack. Heights run from counter height to about 73 inches, in rustic oak, matte black and white. Bottle capacity is listed per shelf - count your bottles by diameter rather than by number, since champagne and burgundy need different spacing. The rotating tower and the taller corner units assemble flat-pack with labelled panels.""",

"jar-candles": """Two kinds of candle share this page. The scented jars are the display side: wood-wick and single-wick vessels from 4 to 22 ounces, in scents like silver birch, cashmere woods, santal and vanilla cupcake, with burn time printed per size. The emergency line is the utility side: unscented soy candles in glass jars rated from 4.5 to 36 hours, sold in six- and twelve-packs for storm kits and power cuts. Wick type sets the mood - a wood wick crackles, cotton burns quiet. Trim to a quarter inch before every light and the burn time on the label holds.""",

"christmas-stockings": """Personalized stockings, mostly. Monogram initials embroidered on 18- and 20-inch stockings, cable-knit and velvet bodies, plus wire name tags and a fireplace hanger for households that hang from a mantel instead of a wall. The 18-to-20-inch range is the size that holds a folded sweater or a stack of small gifts without sagging. Order the letters early: embroidered stockings are the item that runs short before the second week of December, and a mismatched set reads worse than a plain one.""",

"christmas-tree-skirts": """Tree bases, in two styles. Collars are the rigid option - a foldable velvet collar with a scalloped edge, or a slatted solid wood ring that hides the stand without fabric on the floor. Skirts are the soft option, from a 24-inch plush mat for a tabletop tree to a 58-inch round for a full-size fir, in faux fur, burlap, red plaid and snowflake prints. Match the skirt to the stand's footprint rather than the tree height; a 48-inch skirt over a wide metal stand still shows the legs.""",

"artificial-plants": """Faux greenery for the places real plants fail: a hanging string of pearls in a white pot, eucalyptus stems sold 135 to a bundle for arrangements, 72-inch vines, four-packs of 9.5-inch potted plants, and wall planters on geometric metal frames. There is a seasonal line as well - fall leaves and autumn stems for October and November. Plastic greenery reads as plastic when the finish is too glossy, so the pieces here are matte and shaped with variation between leaves. Dust them with a hair dryer on cool instead of a cloth, which flattens the leaf edges.""",

"diffusers": """Handmade glass essential oil diffusers, 150 ml, with a six-hour runtime and auto shut-off when the reservoir runs dry. The glass bodies are blown rather than molded, so the pattern varies slightly between units. That capacity suits a bedroom or a small living room; for an open plan, run two smaller units instead of one large one. Rinse the reservoir with vinegar every few weeks, and use oils labeled for diffusers rather than massage blends, which clog the ceramic disc.""",

"candlestick-holders": """Taper and pillar holders in iron and concrete. Sets of three iron taper holders at graduated heights, matte black L-shaped pillar holders for a corner, gothic candelabras for Halloween, a concrete match holder with a striker, and four-piece fall centrepiece sets. Iron holds a taper straight; concrete and ceramic suit thicker pillars. Check cup diameter against the candles you already own - most tapers are seven eighths of an inch at the base and will wobble in a wide cup.""",

"holiday": """The holiday department in one place: advent calendars, letter ornaments, lighted outdoor displays, porch light covers, clips and light storage, plus the tree, table and door decor that goes with them. Browse it by project rather than by product type - start with whatever is going outside, then the tree, then the table. The hardware line of clips, bulb caps and storage reels is the part that saves a second order in December. Order lighted yard pieces before Thanksgiving; they ship in larger boxes and slow down through December.""",

"party-supplies": """Party supplies for the room, not just the table: foil fringe curtains and papel picado banners for a backdrop, photo booth props, birthday crown and sash sets by age, bulk glow sticks for evening events, and coordinated packs that cover a theme in one order. Age and theme are the two ways to narrow the range - crown sets run from a first birthday to a hundredth, and the packs are grouped by colour story. Check pack counts against the guest list; a fringe curtain covers roughly three feet of wall.""",
}


def words(s):
    return len(s.split())


plan = []
for h, body in COPY.items():
    r = gql("""query($h:String!){ collectionByHandle(handle:$h){ id title
      seo{description} descriptionHtml productsCount{count} } }""", {"h": h})
    c = (r.get("data") or {}).get("collectionByHandle")
    if not c:
        print("MISSING", h); continue
    plan.append({"handle": h, "id": c["id"], "title": c["title"], "n": c["productsCount"]["count"],
                 "existing_len": len(c["descriptionHtml"] or ""), "words": words(body),
                 "descriptionHtml": "<p>%s</p>" % body})

print("planned:", len(plan), "| words min/max:", min(p["words"] for p in plan), max(p["words"] for p in plan))
for p in plan:
    print("  %-24s n=%-5d existing_html=%-5d words=%d" % (p["handle"], p["n"], p["existing_len"], p["words"]))
io.open(OUT + r"\thin_collection_copy_plan.json", "w", encoding="utf-8").write(
    json.dumps(plan, ensure_ascii=False, indent=1))

if APPLY:
    MU = """mutation($input:CollectionInput!){
      collectionUpdate(input:$input){ collection{ id handle } userErrors{field message} } }"""
    ok = err = 0
    for p in plan:
        r = gql(MU, {"input": {"id": p["id"], "descriptionHtml": p["descriptionHtml"]}})
        bad = ("errors" in r) or (r.get("data", {}).get("collectionUpdate", {}).get("userErrors"))
        if bad:
            err += 1; print("  FAIL", p["handle"], json.dumps(r)[:180])
        else:
            ok += 1; print("  ok", p["handle"])
    print("written:", ok, "errors:", err)
