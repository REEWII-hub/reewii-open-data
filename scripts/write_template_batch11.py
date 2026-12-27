# -*- coding: utf-8 -*-
"""Batch 11: hand-written copy for 9 template-body collections."""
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
"candles": """<p>Scented candles built around a single note rather than a bouquet. The range runs from a 19.4-ounce vanilla sugar cookie in soy wax rated 70 hours to an 11.6-ounce sandalwood and tonka jar for aromatherapy, a salted caramel blend, a spiced mulled wine with cinnamon and clove, and a battery-operated flameless pillar with an auto timer for shelves where an open flame is not an option. Large single-wick jars tunnel if burned in short sessions, so plan on a two-hour first burn to set the melt pool.</p>""",

"jar-candles-gift": """<p>Candles bought to be given. Seasonal scents lead: winter forest with pine and cedarwood, a four-pack Christmas set, midsummer night at 14.5 ounces in a three-wick jar, honey apple and spiced apple cider for fall, and an autumn harvest jar. Glass vessels are boxed for gifting, which also means they arrive heavier than the wax weight suggests. When shipping a candle as a gift, pack it upright and check the wax level on arrival; a jar that sat on its side in transit will have a crooked top.</p>""",

"outdoor-and-garden-fire-pits-and-grills": """<p>Propane heat for a patio without a chimney. Output ranges from a 32,000 BTU wood-look MgO column to a 27.76-inch round bowl at 40,000 BTU and 42-inch rectangular tables at 50,000 BTU, several built in reinforced fiberglass with a stone or iron finish. Tables run on a standard 20-pound tank stowed underneath, which is why the clearances matter. Keep the unit ten feet from walls and under no roof overhang, and check local rules: open flame is restricted on many apartment balconies.</p>""",

"comforter-and-bedding-sets": """<p>Duvet inserts and full bedding bundles. Inserts come in white, black and grey all-season fills, including a goose feather and down blend and an ice-silk cooling comforter aimed at hot sleepers; sets add the shams and, in the seven-piece pom-tufted version, a bed-in-a-bag for a girls' room. Match the fill to the season rather than the price: a down blend traps heat, and pairing one with a heavy duvet cover will overheat most sleepers in summer. Check the corner tabs before buying a cover, since inserts without them slide.</p>""",

"bedding-and-textiles-bed-sheets": """<p>Flat and top sheets sold on their own, in stone-washed French linen. The line covers plain flat sheets in cooling linen across queen and king, plus an embroidered-border version for a made-bed look. Linen wrinkles by nature and softens with each wash, so a first-night crease is not a defect. Buy the flat sheet by mattress length plus tuck: a queen needs roughly 90 by 102 inches to tuck under 15 inches of mattress on both sides, and a deep mattress will pull a standard flat sheet loose.</p>""",

"balloons-foil": """<p>Foil rather than latex, which means they hold helium for days instead of hours. The group covers 40-inch number balloons in cream, pink and four other colours for milestone birthdays, a 102-piece Hello Summer decoration kit and a 48-piece farm-animals birthday kit. Foil numbers are filled through a single valve and self-seal, so no knot is needed; overfilling splits the seam at the neck. Helium lifts about one ounce per cubic foot, so a 40-inch number needs a proper tank, not a party pump.</p>""",

"storage-bench": """<p>Benches that hold what the entryway collects. Shoe benches come fluted with a linen cushion, farmhouse style with barn doors and a padded seat, and with adjustable interior shelves; a fabric storage ottoman rated to 660 pounds covers the bedroom end of the bed. Check the interior height before you buy: most shoe benches clear about 6 inches per shelf, which fits flats and sneakers but not boots. Door swing matters too, since a bench in a 36-inch hallway leaves little room to open one.</p>""",

"platform-beds-queen": """<p>Queen platform beds, no box spring required. Styles include a low-profile wood frame with side rails, a contemporary low-profile in wood, a light blue velvet upholstered version, a soft fleece upholstered frame and a storage platform with an ultra-plush headboard and a footboard drawer. Slat spacing decides what mattress works: 3 inches or less suits foam, wider gaps need a bunkie board. Check the side rail height against your mattress depth, since a 14-inch platform plus a 12-inch mattress puts the bed at knee height.</p>""",

"wine-racks-and-cabinets": """<p>Storage for bottles, built into corners and narrow walls. The lineup includes a 53-inch rotating wine tower in a retro corner cabinet with two glass doors, a 72.83-inch tall corner bar cabinet, a drop-down-door wine bar, a five-rack corner unit and a 22-inch solid wood twelve-bottle cabinet. Rotating towers need a clear quarter circle to swing, so leave about 30 inches in front. Bottle counts assume standard 750ml diameters; Champagne and wider Burgundy bottles will not fit every grid.</p>""",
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
io.open(BASE + r"\dist\template_rewrite_plan11.json", "w", encoding="utf-8").write(
    json.dumps(plan, ensure_ascii=False, indent=1))
