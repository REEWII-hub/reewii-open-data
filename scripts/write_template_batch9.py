# -*- coding: utf-8 -*-
"""Batch 9: hand-written copy for 10 template-body collections."""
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
"party-and-celebration-party-packs-and-favors": """<p>Whole parties sold in one box. Birthday kits pair a crown, sash and pearl pin for the seventh or tenth, themed tableware runs from a 120-piece princess castle set with 9-ounce cups serving 20 to a 150-piece black and purple gothic set for Halloween, and trunk-or-treat kits dress a car as Candy Land or an alien landing. Favours come pre-counted, so buy by guest list rather than by theme. Check the serving number on the box before adding a second pack: prints rarely match once a season sells through.</p>""",

"jar-candles-soy": """<p>Soy jar candles, mostly single-wick, scented for rooms rather than for ceremony. The range covers a nine-ounce Santal in amber glass, an 8.5-ounce Old Money blend, a six-piece winter set totalling 42 ounces, salted caramel, an 11-ounce citrus that claims odour elimination, and a sage and walnut jar rated 70 hours at 11.6 ounces. Trim the wick to a quarter inch before each burn and stop at half an inch of wax left. A drafty shelf will tunnel any soy candle, whatever the burn time says.</p>""",

"bedroom-furniture-sets-queen": """<p>Three-piece bedroom sets in queen and king: Fernhollow in black, Kingsley coastal white, Brennan washed taupe, Provence upholstered black, Sutter grey oak and Isadora white, each pairing a bed with a nightstand and a dresser or chest. Frames are engineered wood with veneer or upholstered panels, and sizes run twin through king depending on the finish. Confirm the dresser width against your wall before ordering, and check whether the set ships in one freight drop: three boxes arriving separately need a place to sit indoors.</p>""",

"home-office-desks-and-workstations": """<p>Desks, the chairs that go with them, and the storage beside them. Desk options include a 67-inch L-shaped gaming desk with a pegboard, LED strips and a built-in power outlet, and a 55-inch writing desk with fluted front panels; seating covers ergonomic chairs with adjustable lumbar and seat height, a PU executive chair with tilt lock and a mid-back leather model. File cabinets and media storage fill the wall. Measure from the desk edge to the wall behind: a reclining chair needs about six inches of travel before it hits anything.</p>""",

"dining-and-kitchen-chairs-stools-and-benches": """<p>Seating for the table, priced by the set. There are dining chairs in pairs with PU seats on metal frames, four-packs of black stools on carbon steel legs, a five-in-one stackable solid wood nesting stool set that folds down to a single column for storage, plus benches: a rustic upholstered counter-height version, an antique natural oak bench with a cushion, and a 51-inch oak panel bench that works at an entryway too. Counter-height benches pair with 35 to 37 inch tables; standard dining tables need the 18-inch seat height.</p>""",

"dressers": """<p>Chests and dressers in every width from 32 inches up. A tall black dresser with eight fabric drawers, an eight-drawer wide chest in black wood grain, a 32-inch fluted three-drawer in alder measuring 32 by 16 by 32 inches, a vertical chest with an open top shelf, a rustic grey tower and a six-drawer with a 3D honeycomb front. Fabric-drawer units are lighter and cheaper but sag under heavy loads; solid-wood runners carry more. Measure the bedroom door and the stair landing before a wide chest ships.</p>""",

"sideboards-and-buffets-kitchen": """<p>Servers and buffets for the wall behind the table. The group includes a eucalyptus server in tan, an artisan buffet in brown, a caramel-finish server, a deep coffee server, a fluted cabinet in dark grey with doors, and a white kitchen pantry with pneumatic doors and open shelving. Interior shelves are usually adjustable, which matters if you store platters upright. Check the depth against your walkway: an 18-inch buffet leaves more floor than a 20-inch one, and a dining room with 36 inches behind the chairs is already tight.</p>""",

"wall-decor-and-plaques": """<p>Wooden door and wall pieces, mostly seasonal. Fall brings a scarecrow door wreath, Halloween covers black cat, ghost and pumpkin designs on wooden wreaths, and winter adds a 20-piece wonderland set; two decorative bulletin boards handle the non-seasonal wall. These hang from a single loop or a sawtooth hanger, so a nail into a hollow-core door will not hold one through a windy month. Use a command strip rated above the piece's weight, or drill into the door frame instead of the panel.</p>""",

"lighted-and-neon-signs-marquee": """<p>Marquee numbers and letters, mostly for birthdays. Sizes run three and four feet tall for the big milestone numbers, with smaller white plastic letters and digits for shelves and bedrooms; several models are app-controlled with colour changes and timed on and off. The four-foot numbers arrive in sections that slot together, and they need a wall or a stand with room behind for the cord. Check the outlet location before hanging one over a mantel: an extension cord across a doorway is the usual shortcut and the usual trip hazard.</p>""",

"pillowcases-and-protectors": """<p>Pillowcases by the pack, in the two sizes that cover most beds. Standard 20 by 26 inch cases come in packs of two, four, six, eight and ten, and queen 20 by 30 inch cases follow the same structure, all in brushed microfiber with envelope closures so no zipper touches your face. Buying by the ten-pack keeps a spare set for guests and rotation. Check your pillow's loft before choosing: a high-loft pillow needs a case with a generous gusset, and a standard case will pull at the seams over time.</p>""",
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
io.open(BASE + r"\dist\template_rewrite_plan9.json", "w", encoding="utf-8").write(
    json.dumps(plan, ensure_ascii=False, indent=1))
