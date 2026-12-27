# -*- coding: utf-8 -*-
"""Batch 10: hand-written copy for 11 template-body collections."""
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
"home-d-cor-home-fragrance": """<p>Diffusers rather than candles. The core is a 150ml handmade glass diffuser rated about six hours of runtime per fill, offered across several glass colours and scent options, with a home fragrance bottle and a refill accessory alongside. These are small-room units: a 150ml reservoir scents a bedroom or bathroom, not an open living room. Place one on a shelf above head height with a foot of clearance around it, and wipe the glass with a dry cloth, since oil residue etches painted surfaces over a season.</p>""",

"storage-shelving-and-bookcases": """<p>Vertical storage for books, records and media. Bookcases range from a tempered-glass arched shelf with an anti-tip bracket to a weathered metal-and-synthetic-wood unit, while the tall end covers an 11-tier walnut display cabinet for media and an arched record cabinet with a turntable shelf. There is also 78-inch five-tier adjustable shelving with a pegboard for the garage. Anchor anything over 48 inches to a stud; the arched glass units ship with a bracket for that reason, and a loaded 11-tier cabinet is heavy enough to tip.</p>""",

"dining-tables-round": """<p>Round tops, which solve the corner problem in small dining rooms. The group covers solid American walnut seating four, English knotty oak, solid acacia in light grey, a counter-height round in brown, and two dinettes with clear glass tops, one in walnut and one in black wood. Seating four at a 42 to 48 inch top works; below 40 inches, three chairs is the honest number. A pedestal base buys foot room but blocks less chair legroom than four legs, so measure knee space before pairing with armchairs.</p>""",

"wind-chimes-and-bells-chime": """<p>Chimes bought as gifts and hung for the sound as much as the look. Sizes run 32 inches in bronze, 36 inches at 4.7 pounds for a grandmother, and 37 inches for an aunt, with solar-lit versions shaped as a cat and moon, a Christmas bell mobile and a Halloween ghost chime that charges by day. Heavier tubes ring lower and carry further, so a 4.7-pound set belongs outside, not on a porch under a bedroom window. Hang from a swivel hook so the striker stays centred in wind.</p>""",

"bath-and-laundry-bath-textiles": """<p>What goes on the floor and what you lean on. Door mats cover a dozen patterns sized for a standard 30-inch doorway, and bath pillows fill the tub side: a spa pillow for head, neck and back, an adjustable silicone model, a full-body pillow at extra length and a 5D air-mesh version with lumbar support. Suction cups only hold on smooth tile or acrylic, so a textured or refinished tub needs the strap-and-hook style instead. Air-dry any pillow after use; mesh cores mildew if left wet against porcelain.</p>""",

"novelty-lamps-lantern": """<p>Small lights with a shape to them. A bookshelf lantern styled as a library lamp with a warm LED night light, Chinese paper lanterns with app-controlled RGB output on an MDF and metal frame, and solar garden statues, bear, turtle and frog, each holding a hanging lantern that charges in daylight. The solar figures need six hours of direct sun to run a full evening, and the panel sits on the statue's back, which means a shaded bed or a north-facing porch will leave them dark by ten.</p>""",

"furniture-sets": """<p>Outdoor seating sold as complete sets. Configurations include a six-piece steel-frame sofa set with a three-seat sofa, a two-piece acacia conversation set, three-piece wicker sectionals and a seven-piece wicker set in beige, all with cushions included. Steel frames hold up better in humid climates than powder-coated aluminium, but they rust at weld points if water sits. Check the assembled footprint against your patio: a seven-piece set needs roughly ten by eight feet, and a three-piece sectional still needs a 30-inch walkway behind it.</p>""",

"headboards": """<p>Headboards as the piece you buy first. Options include a chevron-patterned panel in warm wood for twin through king, a white faux-leather tufted eastern king, a black velvet wingback for a queen, an upholstered LED model, a faux-leather brownish grey panel and a glam tufted round storage headboard. Measure from the floor to the top of your mattress before ordering: most panels assume a 20 to 24 inch mattress top, and a low platform bed leaves a headboard floating well above the pillows.</p>""",

"dining-tables-rectangular": """<p>Rectangular tops from 59 inches to 6.6 feet. The lineup includes a walnut top over ceramic at 6.6 feet, a 59-inch transitional table in grey, a self-storing extension leaf, a solid rubber wood top in walnut finish, a solid American walnut seating six and a white glass top on a metal base. Self-storing leaves keep the room clear but add mechanism weight, so two people should move the table. Leave 36 inches between the table edge and the wall for chairs to pull out without scraping.</p>""",

"artificial-plants-and-trees-tree": """<p>Faux trees that carry the corner of a room. Heights run from a 4.3-foot solar Christmas tree sold in pairs and a lighted birch with an auto timer to an 8-foot olive with a natural trunk, a 7-foot banyan with silk leaves, a 5-foot fall olive and a 6-foot eucalyptus. Natural-trunk models look better up close; silk-leaf versions photograph well from across a room. Bend branches outward on arrival and keep faux trees out of direct sun, since UV yellows polyester leaves within a season.</p>""",

"artificial-plants-and-trees-flower": """<p>Stems and bunches for planters and vases. The group includes 16-piece pansy sets that are UV-protected for outdoor planters, fall flower bunches for porch boxes, long-stem roses in patriotic red, white and blue, artificial baby's breath at 19.2 inches tall in 16-piece packs, and a crochet orchid sold as a gift. UV-protected stems fade slower but still fade, so rotate planters each season. For outdoor use, drill a drainage hole in the planter and set the stems in gravel rather than soil.</p>""",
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
io.open(BASE + r"\dist\template_rewrite_plan10.json", "w", encoding="utf-8").write(
    json.dumps(plan, ensure_ascii=False, indent=1))
