# -*- coding: utf-8 -*-
"""Batch 16: 12 more template-body collections."""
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
"artificial-plants-and-trees-hanging": """<p>Hanging and trailing faux greenery, mostly two-packs. Options include small potted hanging plants for a bath or kitchen window, two-packs with geometric metal wall planters, a 3.4-inch by 24-inch mandala vine, a 39-inch faux pothos kit with pot and hanger, string-of-pearls succulents, purple-leaf and ivy vines, four-piece cascading sets, plus 78-inch willow and 73-inch scindapsus garlands that are UV-protected for a covered porch. Hang height matters: a 39-inch vine needs the pot above eye level or the trail lands in the sink.</p>""",

"comforter-and-bedding-sets-twin": """<p>Bed-in-a-bag sets sized twin and twin XL, five or seven pieces. Prints cover cheetah and pink bow, dinosaurs, floral, princess, mouse, ocean animals and glow-in-the-dark planet and ball-game motifs, next to lightweight microfiber floral sets and a feather-down comforter on its own. Glow prints need light to charge and fade by morning, which most kids enjoy anyway. Check the drop: a 54-inch panel on a 12-inch mattress leaves a short overhang, so a twin XL set suits a deep mattress better.</p>""",

"candles-taper": """<p>Ten-inch classic tapers, unscented, in four-, six- and 12-packs rated seven to eight hours of burn. Colours run moss, terracotta, pumpkin orange, burgundy and charcoal for autumn, ice blue, dusty blue and sky blue, plus hot pink and pale pink for parties. Cotton wicks and a straight, draft-free spot are what keep the burn even; a taper near an air vent will tunnel on one side. Trim to a quarter inch before each lighting and seat them firmly, since a 10-inch taper loosens as it burns down.</p>""",

"candles-tealight": """<p>Tea lights by the pack, plus the flameless versions. Palm-wax tealights come in 25, 48, 80, 100 and 300 counts at four hours, with an eight-hour 100-pack, alongside 24-pack colour-changing LED tea lights rated over 200 hours, 12-pack battery versions and a six-pack rechargeable set with remote and 2, 4, 6 and 8 hour timers. There is also a 5.4-inch 2-in-1 fragrance warmer for wax. Real tealights need a heat-safe holder with a lip; bare on a shelf they scorch the finish.</p>""",

"curtains-and-blinds": """<p>Panels, valances and cordless shades. The group includes 54x84 two-panel room-darkening sets, jacquard lined total-blackout panels on rod pocket or back tab, 50x84 twist-tab blackout panels, faux-silk beaded valances at 50x26, a palm-leaf burnout sheer, tufted-stripe lined panels and printed faux-silk or basketweave cordless roman shades at 33 inches, for inside or outside mount. Order panels at 1.5 to 2 times the rod width for folds; a flat-width panel reads as a sheet, not a curtain.</p>""",

"slipcovers-recliner": """<p>Waterproof covers for reclining loveseats and chairs. Most pieces are 100 percent waterproof two-seater covers with a split back that follows the recliner's hinge, held with straps and a non-slip backing, in chocolate, charcoal, dark grey, bean green and off-white, plus oversized recliner chair covers. Measure the outside width arm to arm and the seat depth with the footrest closed. A cover that fits a static sofa will tear at the seam the first time a recliner kicks out.</p>""",

"party-packs-and-favors-favor": """<p>Party favour packs built around 16-ounce goodie cups with lids and straws, in sets of 16, 24 or 36. Themes include K-pop, spider, dinosaur, video game, farm animals, golf, hero, monster truck, movie night, butterfly, under the sea and yellow duck, plus dart battle. Each set covers one guest, so a class of 24 needs the 24 or 36 option with a few spares. Fill cups the night before, not the morning of, and keep lids on until the cake is cut.</p>""",

"toppers-and-protectors": """<p>Mattress protection and comfort layers. Offerings include a cooling nylon protector with HEIQ finish, water-resistant and quiet, cotton percale quilted pads, 3M microfiber pads, a sofa-bed pad, a crib cover, reversible hypoallergenic toppers at 1.5, 3 and 4 inches, and a shredded memory foam pillow. Protectors go under the sheet and over the mattress; a topper goes inside the protector so it does not slide. A 4-inch topper raises the bed height, so fitted sheets need a deeper pocket.</p>""",

"candles-birthday": """<p>Long thin cake candles and novelty sets. Packs run 36 and 40 count in metallic, glitter starry-sky, iridescent pink and white, black and rainbow finishes, with racing-car number candles for a themed cake, and a couple of gift candles aimed at birthdays rather than cakes. Thin metallic candles burn fast, roughly 5 to 7 minutes each, so light them last. Have a damp cloth within reach: foil-wrapped candles drop hot glitter onto frosting.</p>""",

"security-and-flood-lights-exit": """<p>Exit signs and emergency egress marking, electrical and photoluminescent. Stock covers switchable red and green LED signs, single- and double-sided, a 12-pack commercial double-sided set, 4-packs, UL 924 aluminum photoluminescent signs in pairs, adhesive 12-pack non-electrical signs, 12x7 and 10x7 glow decals and stickers, 8.75x3 exit stickers, a 4.8V 700mAh replacement battery in pairs and an AC 85-277V unit with a three-hour battery. Local code decides mounting height and whether photoluminescent signs are accepted; check before you drill.</p>""",

"ornaments-glass": """<p>Hand-blown glass ornaments, mostly small figures for a tree. Designs include You Are My Sunshine, an astronaut with an American flag, celestial moon and man-in-the-moon pieces from a space collection, stained-glass styles, a Christopher Radko piece, a contractor ornament and spiritual gifts, in sizes from 1.25 to 6.25 inches. Glass is thin at the cap, so hang with a ribbon loop rather than a metal hook, and pack each in tissue, not a shared bag. Keep them off lower branches if a pet or toddler is in the room.</p>""",

"photo-albums": """<p>4x6 photo albums from 100 to 600 pockets. Covers come in leather and linen, some with dust and moisture protection, with layouts that hold photos vertically, horizontally or both, four to a page on the larger books. Pocket count is capacity per side, so a 600-pocket album holds 600 prints, not 1,200. Slip-in pockets suit stacks of drugstore prints; for anything you plan to write on, leave a margin and use a photo-safe pen.</p>""",
}

H = "query($h:String!){ collectionByHandle(handle:$h){ id title descriptionHtml } }"
UPD = """mutation($input:CollectionInput!){ collectionUpdate(input:$input){
  collection{ id handle descriptionHtml } userErrors{field message} } }"""


def words(html):
    return len(re.sub(r"<[^>]+>", " ", html).split())


plan, ok, err = [], 0, 0
for h, html in COPY.items():
    c = gql(H, {"h": h})["data"]["collectionByHandle"]
    if not c:
        print("  MISSING", h); err += 1; continue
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
io.open(BASE + r"\dist\template_rewrite_plan16.json", "w", encoding="utf-8").write(
    json.dumps(plan, ensure_ascii=False, indent=1))
