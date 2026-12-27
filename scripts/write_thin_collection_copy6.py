# -*- coding: utf-8 -*-
"""Batch 6: body copy for 12 style x room collections whose product mix matches the title."""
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
"rustic-dining-room-furniture": """<p>Dining tables with visible grain and hardware that looks forged rather than finished. The set runs from a counter-height table in rustic brown with gunmetal legs and a 70.86-inch oval with tapered legs to a golden brown rectangular Guster, an antique white and gray round farmhouse table and an industrial hairpin-leg table in dark pine. Benches and kitchen islands fill the same room, so seating and prep can match the table instead of fighting it. Measure the room's walkway before choosing a counter-height top: stools need about 24 inches of clearance behind them.</p>""",

"modern-dining-room-furniture": """<p>Clean-lined dining pieces where the top does the talking: a 49-inch rectangular table in marble-look MDF, a glass top sized for six to eight, and a metal-base table finished by electroplating rather than paint. Chairs come as pairs, including mid-century silhouettes rated to 300 pounds and paper-rope seats with a farmhouse weave. Buffets and sideboards hold the serving pieces. Check the seat height against your table apron before pairing: a 29-inch table wants an 18-inch seat, and a thicker top changes that number by an inch or more.</p>""",

"industrial-dining-room-furniture": """<p>Five-piece dining sets built on black iron frames, with Windsor-style curved backs in gunmetal gray, square tops, and counter-height versions paired with four stools instead of chairs. Tables run from compact four-seaters to larger rectangular tops, and a few benches and carts carry the same finish into the rest of the room. The weight is in the legs, so assemble on a soft surface and tighten the frame bolts after the top is seated. Check your floor's slope if the table wobbles: adjustable feet solve most of it without shims.</p>""",

"farmhouse-bedroom-furniture": """<p>Bedroom pieces that lean on painted finishes and honest hardware: nightstands with a built-in charging station and USB ports, white bedside sets of two, and three-drawer versions with open shelf space underneath. Beds come as panel frames, a twin with a sliding barn-door headboard and a spliced house bed with a window shelf. Dressers match the case goods. Measure the mattress depth before ordering a panel bed: a 14-inch hybrid sits higher than a standard 10-inch innerspring, which changes how much of the headboard stays visible.</p>""",

"farmhouse-living-room-furniture": """<p>The room is built from textiles and light as much as seating. Plaid and checkered pillow covers come in 18x18 and 20x20 pairs, including a fall plaid set, and they are covers only, so you keep the inserts. Farmhouse chandeliers run from a 19-inch five-light fixture to a three-light rope-wrapped globe, alongside hall trees with a storage bench and a few buffets and accent chairs. Check the canopy and chain drop against your ceiling height before hanging a chandelier over a seating area: eight feet of clearance is the number to aim for.</p>""",

"farmhouse-dining-room-furniture": """<p>Tables that grow for the holiday and shrink for the week: extendable models seating six to ten, a solid wood frame in espresso or natural, and a round table with a 16-inch leaf. Kitchen islands carry the same finish, from a 56-inch with open storage to a 72.8-inch version with drawers, and benches and buffets complete the run. Weigh the leaf storage before you commit: leaves that store inside the table need clearance underneath, and ones stored separately take closet space you may not have.</p>""",

"farmhouse-home-furniture": """<p>Farmhouse pieces that reach past one room: panel beds in antique white and light gray king, a barrel-oak storage panel bed, a twin with a sliding barn door and a spliced house bed with a window shelf, then chandeliers, ceiling fixtures, wall lights, framed art and mirrors. The paint and finish families repeat across categories, which is what makes the look hold together through a hallway. Measure doorways and stair turns before ordering a king panel bed: the headboard ships in one piece far more often than the frame does.</p>""",

"contemporary-bedroom-furniture": """<p>Bedroom sets with LED headboards, upholstered panels and low-profile bases. The beds include a chenille platform in black, a light taupe LED headboard bed in UV-cured finish, a pearl white glam version and a gray wood panel bed, with dressers, nightstands and chests to match. Most of these assemble with cam locks and a screwdriver. Note the headboard height before hanging art above the bed, and check whether the LED strip plugs into the headboard or the wall, since that decides where the outlet needs to be.</p>""",

"contemporary-home-furniture": """<p>Contemporary beds and case goods for the whole house rather than one room. Frames cover a brown cherry panel bed, a plywood platform mattress foundation, a gray upholstered bed and a white engineered-wood LED panel bed, plus tufted fabric beds with nailhead trim, headboards sold on their own, and mirrors. Platform styles need no box spring, which changes the mattress height you should buy. Confirm the slat spacing if you are putting a foam mattress on a platform: wide gaps let foam sag, and a bunkie board fixes it.</p>""",

"mid-century-modern-bedroom-furniture": """<p>Walnut tones, tapered legs and small hardware details. Nightstands carry two-tone faces with metal caps and ball-bearing glides, hidden handles on bracket legs, and a rattan-front version with USB ports and an outlet built in. Platform beds and mid-century bed frames anchor the room, with dressers and a few accent chairs in the same family. Check the drawer depth on a nightstand before buying a pair: a 14-inch deep case fits a lamp and a book, a 12-inch one mostly fits the lamp.</p>""",

"mid-century-modern-dining-room-furniture": """<p>Dining tables in walnut, from the Folia table and its walnut-and-glass dinette sibling to a 48-inch Flynn, an 18-inch-leaf extension and a Nordic rectangle built for apartment kitchens. Benches and armchairs carry the same splayed-leg language, and a cart handles serving. Walnut veneer moves with humidity, so keep the table out of direct sun and away from a heating vent for the first week. If you are seating six at a 48-inch top, plan on a bench rather than six chairs to keep the walkway clear.</p>""",

"mid-century-modern-home-furniture": """<p>Storage first, then the beds that go with it. Sideboards and buffets include a 30-inch solid hardwood low cabinet, a three-door buffet, a 59-inch green accent pantry and a bar cabinet with interior fittings; platform beds and mid-century frames follow the same lines, with desks and media cabinets filling the gaps. These pieces are heavy at the top, so anchor anything over 40 inches tall to a stud. Check the interior dimensions of a bar cabinet against your tallest bottle before assuming it fits upright.</p>""",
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
                 "existing_len": len(re.sub(r"<[^>]+>", "", c["descriptionHtml"] or "")),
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
    time.sleep(0.25)

print("written:", ok, "errors:", err)
for p in plan:
    print("   %-44s %3d words (was %3d chars)" % (p["handle"], p["words"], p["existing_len"]))
io.open(BASE + r"\dist\thin_collection_copy_plan6.json", "w", encoding="utf-8").write(
    json.dumps(plan, ensure_ascii=False, indent=1))
