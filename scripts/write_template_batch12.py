# -*- coding: utf-8 -*-
"""Batch 12: hand-written copy for 10 template-body collections."""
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
"seat-cushions-and-chair-pads-patio": """<p>Cushions and covers for outdoor seating. The group runs from Adirondack and rocking-chair cushions to foldable chaise lounge pads with a headrest, plus zippered covers at 24x24 inches in two and four packs and 18x18 inch sets. Fabric is solution-dyed or polyester with a water-repellent finish, and the covers let you refresh a pad instead of replacing it. Measure the seat depth, not the frame width: a 24-inch cover on a 22-inch cushion leaves slack that pools water and mildews.</p>""",

"string-and-led-strip-lights-christmas": """<p>Holiday light runs sized for roofs, yards and windows. A 272-foot 1000-LED multicolor string plugs in and links end to end, a 66-foot smart RGB set changes colour from an app, and four-packs of 50-LED battery sets cover wreaths and windows without an outlet. There are also 12-inch metal yard stakes in packs of six and app-controlled lighted gift boxes. Add up the wattage before linking plug-in strands: most drivers cap at three to five connected runs, and a longer chain trips the fuse in the plug.</p>""",

"bedroom-furniture-sets": """<p>Bedroom sets in three, four and five pieces. Josephine and Kingsley barrel oak arrive as three-piece sets, Wesley as a four-piece in light taupe, and Harry and a white twin group as five-piece sets with LED lighting built into the headboard; a two-piece wall-mounted shoe rack and dresser also sits here. Frames are engineered wood with veneer, sizes run twin through king. Confirm the box count before delivery day: a five-piece set can arrive in eight cartons, and someone needs to carry them upstairs.</p>""",

"bar-carts-and-serving-carts": """<p>Carts that roll, mostly three tiers. The line includes a three-tier cart with glass shelves and locking casters, a white rolling kitchen island with an eight-bottle rack, two-tier Allen carts in white-and-chrome and black-and-chrome, and a 16-inch natural wood cart for tight corners. Glass shelves hold bottles but not a full ice bucket. Lock the casters before loading, and check the cart's width against your doorway: a 30-inch cart will not pass a 28-inch frame, even on wheels.</p>""",

"photobooth-props-backdrop": """<p>Backdrops and the props people hold in front of them. Sizes run from a first-birthday banner and a sweet-sixteen backdrop to a custom 10x6 foot printed cloth, plus a memorial photo banner offered in nine sizes and a Halloween design; three-piece retro taxi props and a couple of photo booth sign sets round it out. Printed cloth arrives folded, so hang it and let it relax for a day, or steam the back at low heat. Check the grommet spacing against your stand before the event.</p>""",

"gazebos-and-canopies": """<p>Structures and the hardware that keeps them usable. The group covers a 10x10 foot gazebo tent for weddings and parties, a 20x60 foot heavy-duty carport with double doors and clear PVC windows, a 42-inch waterproof outdoor ceiling fan with light, replacement canopy tops in six-inch sizes, and no-drill string light clips made for pergolas. Anchor any canopy with stakes and guy lines even on a calm day, and take the top off before wind over 25 mph: frames survive, fabric does not.</p>""",

"path-and-post-lights": """<p>Low-voltage and solar light for the ground plane. Solar pathway stakes run on a rechargeable cell and switch on at dusk, with step lights, in-ground fixtures, deck lights and umbrella lights covering the rest of the path. Solar units need four to six hours of direct sun to run a full night, so a walkway under a tree canopy needs a wired fixture instead. Space path lights eight to ten feet apart for an even pool of light rather than a runway effect.</p>""",

"sheds-and-outdoor-storage": """<p>Metal sheds and deck boxes for everything the garage rejects. Sizes run from a 10x8 foot garden shed with a hinged door to a 14x10 foot tool shed at 780 cubic feet with built-in shelving, alongside a 260-gallon XXL deck box that doubles as outdoor bench storage. Check your local permit threshold before ordering: many municipalities require a permit above 100 square feet or 10 feet in height, and a metal shed needs a level base, ideally a poured pad.</p>""",

"island-and-billiard-lights": """<p>Pendant fixtures for pool tables and kitchen islands. Most of the group is billiard lighting: a four-light stained-glass pool table lamp with a bear-at-the-table motif, Sasquatch versions in the same glass style, and hanging fixtures built to throw light down onto felt rather than across the room. Three island pendants in black or farmhouse white with opal glass fill the kitchen side. Hang a pool light 32 to 36 inches above the felt; higher washes the table, lower blocks the shot.</p>""",

"dining-tables-extendable": """<p>Tables that gain seats when the family arrives. Models include a 41-to-78 inch oval seating four to eight, an angled double-pedestal in wheat oak veneer, a contemporary brown with an extension leaf, a dark cherry double pedestal and a trestle with an 18-inch leaf. Leaf storage matters: self-storing leaves travel inside the table, separate leaves need a closet. Leave 36 inches from the table edge to the wall for chairs, and check the leg position, since a pedestal clears knees that corner legs do not.</p>""",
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
io.open(BASE + r"\dist\template_rewrite_plan12.json", "w", encoding="utf-8").write(
    json.dumps(plan, ensure_ascii=False, indent=1))
