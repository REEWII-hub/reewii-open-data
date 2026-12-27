# -*- coding: utf-8 -*-
"""Write answer_block + answer_note metafields for 20 collections, then read back."""
import io, json, time, urllib.request, urllib.parse

BASE = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data"
env = dict(l.strip().split("=", 1) for l in
           io.open(r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-seo\.env",
                   encoding="utf-8-sig").read().splitlines()
           if "=" in l and not l.strip().startswith("#"))
SHOP = env["SHOPIFY_SHOP"].replace(".myshopify.com", "") + ".myshopify.com"
VER = env["SHOPIFY_API_VERSION"]
b = urllib.parse.urlencode({"grant_type": "client_credentials",
                            "client_id": env["SHOPIFY_CLIENT_ID"],
                            "client_secret": env["SHOPIFY_CLIENT_SECRET"]}).encode()
TOK = json.loads(urllib.request.urlopen(
    urllib.request.Request("https://%s/admin/oauth/access_token" % SHOP, data=b), timeout=30).read())["access_token"]


def gql(q, v=None):
    payload = json.dumps({"query": q, "variables": v or {}}).encode()
    req = urllib.request.Request("https://%s/admin/api/%s/graphql.json" % (SHOP, VER), data=payload,
                                 headers={"X-Shopify-Access-Token": TOK, "Content-Type": "application/json"})
    r = json.loads(urllib.request.urlopen(req, timeout=90).read())
    if "errors" in r:
        raise RuntimeError(json.dumps(r["errors"])[:400])
    return r


ground = {g["handle"]: g for g in json.load(io.open(BASE + r"\dist\answer_block_grounding.json", encoding="utf-8"))}

BLOCKS = {
"living-room-sofas-and-sectionals":
 "Sectionals, loveseats, sofa beds and fitted slipcovers: 1,506 listings. Stated dimensions on these rows run 16.5 to 130 inches, which spans a slipcover seam to a full sectional run. Measure the wall and the doorway first, and remember a 79-inch sofa bed is limited by its depth through a door, not its length.",
"bedroom-beds-and-bed-frames":
 "1,825 beds and frames, mostly twin to queen platform, bunk and storage-drawer builds. Dimensions stated in the listings run 14 to 63.4 inches. Before ordering, check the side-rail height, whether the frame takes a box spring, and the clearance under the bed if you need drawer access.",
"dining-and-kitchen-chairs-stools-and-benches":
 "316 chairs, stools and benches, sold as singles, pairs and four-packs, including counter-height benches. Seat and overall sizes cited run 16.1 to 64.96 inches. A 30-inch table wants an 18-inch seat height, and every chair needs about 30 inches of pull-out behind it.",
"storage-shelving-and-bookcases":
 "212 bookcases, display cabinets and shelving units, from deep media towers to 130-inch wall runs. Heights reach 78 inches on the taller metal units, which ship with tip-restraint hardware. Anything above 48 inches should be anchored to a stud, and shelf depth should be checked against the boxes it will hold.",
"lighting-string-and-led-lights":
 "424 string, fairy and LED strip sets, from 33 ft battery runs to 80 ft two-pack outdoor strings. Fixture lengths cited run 43 to 100 inches. Check three things before buying: the lead cable length, whether sets link end to end, and the IP rating for anything staying outside.",
"bedding-and-textiles":
 "2,347 blankets, throws, pillows, sheet sets and comforters, including heated and weighted options. Stated sizes run from a 20-inch pillow to a 110-inch comforter drop. Weighted blankets should be matched to body weight, and heated ones should carry an auto-off timer and an ETL mark.",
"home-office-desks-and-workstations":
 "317 desks, workstations and office chairs, from 55-inch writing desks to 67-inch L-shaped gaming desks with outlets and pegboards. Depths and heights cited run 15.7 to 94.5 inches. Leave 30 inches behind the chair for roll-back, and set the desk top near your seated elbow height.",
"outdoor-and-garden":
 "1,038 outdoor pieces: fountains, fire pits, garden stakes, planters and lighting. Stated heights run 9.4 to 79.5 inches, with resin fountains at the tall end. Fountains and fire features need a level, frost-safe base plus a nearby outlet or hose before they go in.",
"wall-decor-and-plaques":
 "244 wall pieces, largely seasonal door wreaths, wooden signs and plaques rather than framed art. Sizes cited run 24 to 48 inches on the larger wreaths and signs. Hang a wreath with its centre at eye level on a hook rated for the weight, and check the door swing clearance.",
"dressers":
 "286 dressers and chests, from 32-inch three-drawer units to 63-inch wide eight-drawer chests, some with fabric drawers. Stated widths run 15.7 to 63 inches. Keep 30 inches clear in front for the drawers to open, and anchor any chest taller than 30 inches to the wall.",
"accent-tables":
 "36 side and accent tables, round, rectangular and pedestal, with heights from 15.7 to 39.37 inches. A side table should sit within about 2 inches of the sofa arm height. Check the footprint against the walkway, since 18 inches between sofa and table is the practical minimum.",
"bar-carts-and-serving-carts":
 "119 bar and serving carts, two and three tier, with and without casters, plus bottle-rack models. Stated dimensions run 13.1 to 70 inches. Measure the doorway the cart must roll through, and check for locking casters if it will hold glassware.",
"planters-and-pots":
 "86 planters, stands and raised beds, from 5.5-inch tabletop pots to 96-inch raised garden beds. Check drainage before filling: a pot with no drainage hole needs a liner, and a raised bed holding wet soil needs a level base under all four corners.",
"baskets-bins-and-chests":
 "86 baskets, bins and storage chests, including lidded wicker, fabric closet drawers and 30-inch lift-top chests. Stated sizes run 5.38 to 39.9 inches. Check the interior height against what you are storing, and use the safety hinge on any lift-top chest.",
"bath-and-laundry-bath-textiles":
 "169 bath textiles, mostly tub pillows, bath rugs and mats rather than towels. Stated sizes run 5.51 to 56 inches. A bath mat needs a non-slip backing on tile, and a suction-backed tub pillow holds best on a smooth wet surface rather than a textured or matte one.",
"home-d-cor-home-fragrance":
 "229 fragrance pieces, chiefly 150 ml glass essential-oil diffusers with a stated 6-hour runtime, about 5 inches in diameter and 9 inches tall. Match the room size to the runtime you want, and keep the mist off finished wood and electronics.",
"artificial-plants-and-trees":
 "88 artificial plants and trees, from 4-inch potted stems to 8 ft olive and banyan trees with natural trunks. Stated heights run 5 to 82.7 inches. Measure ceiling and doorway clearance for anything above 6 ft, and check the pot weight if it sits where air moves.",
"bedroom-mattresses-and-bases":
 "79 mattresses, adjustable bases and air beds. The adjustable bases come in twin long, full, queen and king, with massage, USB and zero-clearance options. Check the deck height, and leave wall clearance behind the head so the base can articulate without hitting the wall.",
"coffee-tables":
 "192 coffee tables, round, oval, glass and storage models, with stated heights from 12 to 48.42 inches. A coffee table should sit 16 to 18 inches below the seat height, with 18 inches of walkway to the sofa. Size the table to the sofa, not to the room.",
"nightstands":
 "1,261 nightstands and bedside pieces, including charging stations, clip-on bunk shelves and two-drawer cabinets. Stated depths run 15 to 32 inches. A nightstand top should land within about 2 inches of mattress height, and the drawer should clear the bed frame.",
}

ORDER = ["living-room-sofas-and-sectionals", "bedroom-beds-and-bed-frames",
         "dining-and-kitchen-chairs-stools-and-benches", "storage-shelving-and-bookcases",
         "lighting-string-and-led-lights", "bedding-and-textiles",
         "home-office-desks-and-workstations", "outdoor-and-garden", "wall-decor-and-plaques",
         "dressers", "accent-tables", "bar-carts-and-serving-carts", "planters-and-pots",
         "baskets-bins-and-chests", "bath-and-laundry-bath-textiles", "home-d-cor-home-fragrance",
         "artificial-plants-and-trees", "bedroom-mattresses-and-bases", "coffee-tables", "nightstands"]

MUT = """mutation($metafields:[MetafieldsSetInput!]!){
  metafieldsSet(metafields:$metafields){
    metafields{ id key namespace value }
    userErrors{ field message }
  }
}"""
READ = """query($id:ID!){ collection(id:$id){
  handle
  ab: metafield(namespace:"custom", key:"answer_block"){ value }
  an: metafield(namespace:"custom", key:"answer_note"){ value }
} }"""

applied, ok, err = [], 0, 0
for h in ORDER:
    g = ground.get(h)
    if not g:
        print("SKIP no grounding", h); continue
    text = " ".join(BLOCKS[h].split())
    note = ("Units: inches as stated in listing titles. %s listings scanned 2026-12-20; ranges describe titles, not every variant." % format(g["n"], ","))
    mfs = [
        {"ownerId": g["id"], "namespace": "custom", "key": "answer_block",
         "type": "multi_line_text_field", "value": text},
        {"ownerId": g["id"], "namespace": "custom", "key": "answer_note",
         "type": "single_line_text_field", "value": note},
    ]
    r = gql(MUT, {"metafields": mfs})
    ue = r["data"]["metafieldsSet"]["userErrors"]
    if ue:
        print("  FAIL", h, json.dumps(ue)[:120]); err += 1; continue
    back = gql(READ, {"id": g["id"]})["data"]["collection"]
    same = (back["ab"]["value"] or "").strip() == text and (back["an"]["value"] or "").strip() == note
    ok += 1 if same else 0
    print("  %-46s words=%-3d chars=%-4d readback=%s" % (h[:46], len(text.split()), len(text), "OK" if same else "MISMATCH"))
    applied.append({"handle": h, "id": g["id"], "block": text, "note": note})
    time.sleep(0.15)

print("\nwritten+verified: %d/20, errors: %d" % (ok, err))
io.open(BASE + r"\dist\answer_blocks_collections.json", "w", encoding="utf-8").write(
    json.dumps(applied, ensure_ascii=False, indent=1))
