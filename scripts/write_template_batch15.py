# -*- coding: utf-8 -*-
"""Batch 15: 11 more template-body collections (+2 title accuracy fixes)."""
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
"novelty-lamps-salt": """<p>Himalayan salt lamps, plus the bulbs and cords that keep them lit. Shapes run from a 6-inch cube and a 7-inch rock lamp with a switch to a touch-control dimmable rock and remote models at 5.5 inches and 9 to 11 inches (11 to 15 pounds) with 16 colours. Parts include E12 15W and E26 3W 2200K amber bulbs, A60 dimmable amber bulbs, two-pack five-foot dimmer cord kits with six E12 bulbs, and a diffuser tray version. Salt pulls moisture from the air, so keep one on continuously in damp months or it will weep onto the shelf.</p>""",

"novelty-lamps-disco": """<p>Mirror balls, motors and the party lights around them. The line covers six-inch mirror balls on 10 RPM motors, motors adjustable at 0, 3, 6, 9, 12 and 15 RPM with built-in light, five-, eight-, 10- and 15-RPM rotating balls, 18-LED four-colour units, two-pack USB strobe balls that react to sound, a seven-mode DJ lamp with remote, a black-light 2-in-1 and an 8.6-inch crescent moon decor piece, plus LED disco earrings and a cowgirl hat. A six-inch ball needs a ceiling hook rated for the motor's torque; a suction cup will drop it.</p>""",

"bedroom-furniture-sets-full": """<p>Complete full-size bedroom sets, four or five pieces, typically bed, dresser, mirror and one or two nightstands. Styles span transitional white rubber wood, contemporary black and engineered-wood taupe, LED-headboard sets, grey storage beds with drawers, high-gloss white and an upholstered dark cocoa set. Every set here is full size, not queen, so confirm the mattress you own before ordering. Delivery arrives as multiple cartons on different days; check each box against the packing list before assembly, since a missing side rail stalls the whole build.</p>""",

"path-and-post-lights-umbrella": """<p>Lights that clamp into a patio umbrella pole. Options include 120-LED cordless solar units, 60-globe battery models on auto timer, 4000mAh rechargeable versions on a 5000K remote, 12-colour-mode rechargeables, G40-bulb styles, dual-power units that run on battery or rechargeable pack, and 10 to 25 hour runtimes. Most clamp to a 1.5 to 2 inch pole; measure the pole above the crank before ordering. Point the solar panel at open sky, not through the canopy, or the battery never fills.</p>""",

"doormats": """<p>Rubber doormats sized for real doorways. The half-circle all-season mats come at 29.5 by 17 inches in seven sizes and eight colours from charcoal to tangerine, next to rectangular heavy-duty mats at 47x34, 47x17 and 5x17, including an OEKO-TEX-backed entry mat. Half-circle mats suit a single door with a step; long rectangles suit double doors and mudrooms. Measure the swing of the door and the threshold height: a mat thicker than 5/8 inch catches on an inward-opening door.</p>""",

"security-and-flood-lights-spotlight": """<p>Spotlights for walls, plants and displays, mostly rechargeable. The group has 4000mAh and 5500mAh indoor spots with remote, three colour temperatures and a daily auto timer, two-pack plant uplights, USB 5V mini spots for displays, ceiling-mounted art lights at 4000mAh, floor can uplights in pairs, a 10-pack of battery mini spots with 15 spare cells, and 12-pack colour-changing solar spots for outdoors. Aim uplights from 12 to 18 inches out and 10 inches off the wall; closer than that and the beam edge turns into a hard line.</p>""",

"accent-tables": """<p>End tables, side tables and coffee tables in one place. Pieces include a 31.5-inch two-tier stainless side table, 16.2-inch one-shelf coffee tables in white or black wengue with natural oak, a 24-inch round hammered-tray table in gold, terrazzo and concrete-finish rounds on adjustable feet, a three-tier round side table, an end table with USB charging, a two-piece rectangle-and-round nesting set, 39.37-inch oval glass tables on gold legs, and a 39.37-inch walnut lift-top. Check the sofa seat height: a coffee table should sit level with or just below it, roughly 16 to 18 inches.</p>""",

"security-and-flood-lights-flood": """<p>Floodlights for yards, work areas and events. Stock spans 30W RGB units with 120 colours, 30W blacklight floods, 80W at 8,000 lumens, 120W at 12,000 lumens, 300W at 30,000 lumens, 5000-lumen solar flood lights with motion sensor and remote, two-pack solar street lights at 6500K and 13,000 lumens, a HomeGuard two-light wall or ceiling fixture and an adjustable twin-par holder at 120 volts. A 300W plug-in unit needs its own circuit; daisy-chaining it on a lighting run trips the breaker.</p>""",

"greenhouses-and-raised-beds": """<p>Wood and galvanized raised beds with the parts that support them. Sizes run 48x24x30 inches and 72x24x30 inches in scalloped and divider-panel versions rated to 300 pounds, elevated planter stands, a two-pack 6x3x1 foot oval galvanized kit, 4x2x1 foot two-packs, drillable 17.5-inch pots and a Bluetooth thermometer and hygrometer rated to 260 feet. Beds are measured outside; a 48x24 bed holds roughly 20 cubic feet of soil, so budget the fill before delivery, not after.</p>""",

"pendant-drops-and-finials": """<p>Personalized and photo ornaments, plus loose hanging crystals. Options include 2026 photo-and-text ornaments for couples, letter ornaments, a double-sided crystal photo ornament, family, sisters and nursing-themed designs, a 3.5-inch 2D acrylic cookie jar ornament, a six-piece Buddy the Elf set, a hand-blown University of Georgia glass ball and 100-piece acrylic hanging crystals for centrepieces. Upload a photo at 300 dpi or better; anything pulled from social media prints soft at four inches. Order custom pieces early, since personalization adds production days.</p>""",

"furniture-sets-wood": """<p>Acacia and wood outdoor sets, dining and conversational. Configurations include a three-piece dining table with two benches on a steel frame, five-piece wicker bar sets, four-piece sofa sets seating five, a Hawaiian-style bar-height set with a PE grass canopy, four-packs of acacia club chairs with cushions, two-piece conversation seats in teak finish, a set of two acacia dining chairs with grey cushions and a seven-to-eight person dining set. Acacia needs oiling once a year; untreated, it greys within two seasons. Cover or store cushions, since they hold rain for days.</p>""",
}

TITLE_FIX = {
    "pendant-drops-and-finials": "Personalized Christmas Ornaments | ReeWii",
    "furniture-sets-wood": "Wood Patio Furniture Sets | ReeWii",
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
        print("  title %-32s %-38s -> %s %s" % (h, c["title"][:38], TITLE_FIX[h],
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
io.open(BASE + r"\dist\template_rewrite_plan15.json", "w", encoding="utf-8").write(
    json.dumps(plan, ensure_ascii=False, indent=1))
