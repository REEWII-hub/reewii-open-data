# -*- coding: utf-8 -*-
"""Batch 17: final 14 writable template-body collections (+3 title accuracy fixes)."""
import io, json, re, time, urllib.request, urllib.parse

BASE = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data"
env = dict(l.strip().split("=", 1) for l in
           io.open(r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-seo\.env",
                   encoding="utf-8-sig").read().splitlines()
           if "=" in l and not l.strip().startswith("#"))
SHOP = env["SHOPIFY_SHOP"].replace(".myshopify.com", "") + ".myshopify.com"
VER = env["SHOPIFY_API_VERSION"]
body = urllib.parse.urlencode({"grant_type": "client_credentials",
                               "client_id": env["SHOPIFY_CLIENT_ID"],
                               "client_secret": env["SHOPIFY_CLIENT_SECRET"]}).encode()
TOK = json.loads(urllib.request.urlopen(
    urllib.request.Request("https://%s/admin/oauth/access_token" % SHOP, data=body), timeout=30).read())["access_token"]


def gql(q, v=None):
    payload = json.dumps({"query": q, "variables": v or {}}).encode()
    req = urllib.request.Request("https://%s/admin/api/%s/graphql.json" % (SHOP, VER), data=payload,
                                 headers={"X-Shopify-Access-Token": TOK, "Content-Type": "application/json"})
    r = json.loads(urllib.request.urlopen(req, timeout=60).read())
    if "errors" in r:
        raise RuntimeError(json.dumps(r["errors"])[:300])
    return r


COPY = {
"camping-and-gear": """<p>Wagons, coolers and the odd camp essential. Folding wagons run from a 140-litre model with a removable canopy and a 350-pound collapsible frame up to a 480-pound canopy wagon, a 500-pound 3-in-1 with bench seat and storage, a dual-layer expandable version that doubles its floor, a four-wheel trolley with bench and dog leash, and a fishing cart with rod holders and oversized wheels. Coolers include an 80-quart rolling chest that holds 50 bottles or 110 cans, 40-quart floating and vacuum-insulated boxes and a 5.3-gallon portable toilet with carry bag.</p>""",

"garden-tools": """<p>Outdoor power equipment and the hand tools around it. Generators run 1,200 to 5,500 watts in inverter form, all EPA compliant, next to an 1,800W portable power station, a 3-inch 264 GPM water pump on a 212cc engine, a 30-amp 10-circuit transfer switch, a 400 kg lawn mower jack, a 14-inch five-blade reel mower with catcher, a 16-gallon push-tow roller, a compost bin and a height-adjustable snow shovel. Inverter output is what protects electronics; a conventional generator will not run a modem cleanly without one.</p>""",

"seat-cushions-and-chair-pads": """<p>Cushions cut for specific seats. Round bar-stool pads come in 12, 13 and 14 inch diameters in black, grey, beige and green, with rectangular saddle-stool versions, plus memory-foam recliner sets that include a lumbar pillow, gel cushions for long sitting, a tufted back-rest cushion and a waterproof porch-swing pad. Measure the seat pan, not the stool's widest point: a 14-inch pad hung over a 12-inch pan curls at the edge and slides forward every time you sit.</p>""",

"dining-and-kitchen-dining-sets": """<p>Table-and-chair sets, indoor and out. Configurations include five-piece acacia round outdoor sets with cushioned seats, a six-foot steel table with chairs and an umbrella hole at 162 pounds shipping weight, five-piece sets for four in wood, glass and faux leather, counter-height sets, a farmhouse round extendable in natural wood, a kitchen island set with four solid wood chairs, four drawers and glass-door cabinets, a 59-inch bar table with a power outlet, bar tables with benches and a Montessori weaning table for toddlers. Measure the chair pull-out: each seat needs about 30 inches of clearance behind it.</p>""",

"coffee-tables-mdf": """<p>Coffee tables built on MDF with veneer, glass or fibre tops. Models include a rotating two-drawer table, a 39.3-inch lift-top with a hidden compartment and two drawers, a 29.5-inch round lift-top with drawer, farmhouse slatted-shelf tables at 72 pounds and a round lift-top with storage, a colour-blocked flip-top, a 360-degree rotating oak-veneer table, an oval 48.42-inch curved table, a 31.88-inch travertine-look drum, a 33.46-inch sunburst top, plus butterfly and square iron-and-MDF versions. MDF hates standing water, so use coasters and wipe spills the same day.</p>""",

"furniture-sets-metal": """<p>Metal patio sets, from a bistro pair to a seven-piece sectional. Pieces run three-piece patio sets rated 350 pounds per seat, sets of two all-weather armchairs, a 48-inch two-seater loveseat, a 70-inch three-seat sofa, a khaki-frame set with grey cushions, three-piece bistro sets in compact folding form, a seven-piece minimalist sectional, and five- and seven-piece dining sets with 40.6- to 52.95-inch tables. Powder-coated steel survives winters better than painted tube; cover it anyway, since standing water finds every seam.</p>""",

"nesting-tables": """<p>Two-piece nesting tables for small rooms. Sets include round wood-topped tables on tripod bases, 23.6-inch rounds in tempered glass on metal frames, grey and gold accent versions, faux-marble tops for tight apartments and white tops on gold circular frames. Nesting works because the smaller table slides under the larger: check the height difference, usually two to three inches, and keep the pair on a rug, since felt-free metal feet scratch hardwood when they slide.</p>""",

"storage-cabinets-and-lockers-metal": """<p>Metal cabinets and outdoor boxes. Indoors there are 70- to 71-inch steel cabinets, a 70.87-inch corner unit with adjustable shelves, a two-door white cabinet, an Ironclad 71-inch cabinet, a rolling toy cabinet on casters, a wine cabinet with a removable 12-bottle rack, a fingerprint and password safe and a potting bench with a metal top. Outdoors the line covers 190-, 200- and 260-gallon waterproof deck boxes with lockable lids and garbage-bin sheds for two cans. Anything left outside needs a slight slope so rain runs off the lid.</p>""",

"bases-and-foundations": """<p>What sits between the frame and the mattress. Adjustable bases appear as the P2 in twin long, queen and king with massage, USB and LED night light, and the Model 3 at zero clearance, alongside metal mattress foundations, a box spring with washable fabric cover, a 74.6 by 37.6 by 2 inch box spring with silent pads, solid pine and heavy-duty wood beds rated to 600 pounds, a metal frame with a charging station, and a 0.4-inch foldable twin bunkie board. A bunkie board adds support on an old slat base; it does not fix a broken slat.</p>""",

"path-and-post-lights-step": """<p>Step and stair lighting, wired and battery. The wired side is the STP2 louvered LED step light at 120 volts, in white, black and oil-rubbed bronze, horizontal or vertical, with a photocell for dusk-to-dawn and warm white 3000K, alongside 4.5-inch photocell versions. Battery and solar options cover four-pack PIR motion stair lights, six-pack solar stair lights in seven fixed colours, 4.6-inch solar ground lights, a four-pack RGB gradient motion lamp and a KMG-3233 triggered stair kit. Louvered fixtures cast light down the tread, not into eyes, so mount at the riser top.</p>""",

"pools-and-spa": """<p>Above-ground and inflatable pools with the parts that make them usable. Inflatable sizes run 118.11 by 25.98 inches, 141.73 by 29.92 and butterfly coil-mesh rounds from 183 to 366 cm, paired with 40x20-foot solar covers, a triple-stitched mesh safety cover, a 15-foot dome enclosure, an 18-foot retractable cover and a 70,730 BTU inverter heat pump. There is a four-step safety ladder, a 500-count ball pit for the kids and a pool towel rack. A solar cover held on a reel adds several degrees; without one, most heat pumps run constantly to hold temperature.</p>""",

"comforter-and-bedding-sets-full": """<p>Full-size bed-in-a-bag sets, mostly five and seven pieces. Prints cover an officially licensed movie set, cheetah, blue-and-white bow plaid, chicken, pink and colourful bows, cartoon cars, 3D soccer and basketball, 3D blue dinosaur and a mineral emerald or purple solid. Every set here is cut for a full mattress, so a queen needs a different SKU. Wash the comforter alone on cold the first time: print sets can bleed onto the sheets, and a full-size comforter fills a household machine.</p>""",

"easels-and-display-racks": """<p>Display stands and the drying racks that share the aisle. Options include six-pack acrylic book stands, five-pack acrylic plate stands, two-piece iron plate stands adjustable from 4 to 12 inches, a 20-piece acrylic card holder set, powder-coated iron plate holders, a lightweight black steel floor poster easel, plus a 35.4-inch stainless drying rack in navy and an oversized collapsible rack rated to 50 pounds. Match the stand to the piece: a 12-inch plate needs a deeper lip than a card, and acrylic stands yellow in direct sun.</p>""",

"bed-guardrails": """<p>Handrails for outdoor steps, in one- to four-step lengths. Options include a rail sized for one or three steps, a two-to-three-step porch and deck post railing and a four-step galvanized steel rail that also works on indoor stairs. Deck and porch mounts need blocking or a post at the right height; bolting into fascia alone will pull out under a lean. Standard railing height is 34 to 38 inches above the tread nosing, and local code may require both sides of a stair.</p>""",
}

TITLE_FIX = {
    "garden-tools": "Outdoor Power Equipment & Garden Tools | ReeWii",
    "furniture-sets-metal": "Metal Patio Furniture Sets | ReeWii",
    "bed-guardrails": "Outdoor Stair Handrails | ReeWii",
}

H = "query($h:String!){ collectionByHandle(handle:$h){ id title descriptionHtml } }"
UPD = """mutation($input:CollectionInput!){ collectionUpdate(input:$input){
  collection{ id handle descriptionHtml } userErrors{field message} } }"""
MF = """mutation($m:[MetafieldsSetInput!]!){ metafieldsSet(metafields:$m){ metafields{key value} userErrors{field message} } }"""


def words(html):
    return len(re.sub(r"<[^>]+>", " ", html).split())


plan, ok, err = [], 0, 0
for h, html in COPY.items():
    c = gql(H, {"h": h})["data"]["collectionByHandle"]
    if not c:
        print("  MISSING", h); err += 1; continue
    if h in TITLE_FIX:
        r = gql(MF, {"m": [{"ownerId": c["id"], "namespace": "global", "key": "title_tag",
                            "type": "single_line_text_field", "value": TITLE_FIX[h]}]})
        ue = r["data"]["metafieldsSet"]["userErrors"]
        print("  title %-24s %-34s -> %s %s" % (h, c["title"][:34], TITLE_FIX[h],
                                                "OK" if not ue else json.dumps(ue)[:100]))
    r = gql(UPD, {"input": {"id": c["id"], "descriptionHtml": html}})
    ue = r["data"]["collectionUpdate"]["userErrors"]
    if ue:
        print("  UPD-FAIL", h, json.dumps(ue)[:120]); err += 1; continue
    got = (r["data"]["collectionUpdate"]["collection"] or {}).get("descriptionHtml", "")
    if got.strip() != html.strip():
        print("  READBACK-DIFF", h, len(got), len(html)); err += 1
    else:
        ok += 1
    plan.append({"handle": h, "id": c["id"], "words": words(html),
                 "old_words": len(re.sub(r"<[^>]+>", " ", c["descriptionHtml"] or "").split()),
                 "descriptionHtml": html})
    time.sleep(0.3)

print("written:", ok, "errors:", err)
for p in plan:
    print("   %-46s %3d words (template was %3d)" % (p["handle"], p["words"], p["old_words"]))
io.open(BASE + r"\dist\template_rewrite_plan17.json", "w", encoding="utf-8").write(
    json.dumps(plan, ensure_ascii=False, indent=1))
