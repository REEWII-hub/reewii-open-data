# -*- coding: utf-8 -*-
"""Batch 2: answer blocks for 10 data-grounded collections (every number read off a published table)."""
import io, json, urllib.parse, urllib.request

env = {}
for l in io.open(r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-seo\.env", encoding="utf-8-sig").read().splitlines():
    l = l.strip().lstrip("\ufeff")
    if "=" in l and not l.startswith("#"):
        k, v = l.split("=", 1)
        env[k.strip().strip('"').strip("'")] = v.strip().strip('"').strip("'")
SHOP, VER = env["SHOPIFY_SHOP"], env["SHOPIFY_API_VERSION"]
b = urllib.parse.urlencode({"grant_type": "client_credentials", "client_id": env["SHOPIFY_CLIENT_ID"],
                            "client_secret": env["SHOPIFY_CLIENT_SECRET"]}).encode()
TOK = json.loads(urllib.request.urlopen(urllib.request.Request(
    "https://%s/admin/oauth/access_token" % SHOP, data=b), timeout=40).read())["access_token"]


def gql(q, v=None):
    p = json.dumps({"query": q, "variables": v or {}}).encode()
    r = json.loads(urllib.request.urlopen(urllib.request.Request(
        "https://%s/admin/api/%s/graphql.json" % (SHOP, VER), data=p,
        headers={"X-Shopify-Access-Token": TOK, "Content-Type": "application/json"}), timeout=90).read())
    if "errors" in r:
        raise RuntimeError(json.dumps(r["errors"])[:500])
    return r["data"]


def note(table, rows, page):
    return ("Inches unless stated, cm in brackets. Source: ReeWii Open Data, %s (%d rows, v2.2.0, "
            "concept DOI 10.5281/zenodo.25243603), table page %s; verified 2026-12-20." % (table, rows, page))


BLOCKS = {
 "dining-tables": (
  "A 60 x 36 in rectangular table seats six and needs a 132 x 108 in room once 36 in of chair pull-out and "
  "44 in of walkway are counted. A 48 in round table seats four, six in a pinch, in a 120 x 120 in room.",
  note("dining-table-room.csv", 12, "/pages/dining-table-sizes")),
 "dining-chairs": (
  "Pull a dining chair out with only 30 in to the wall and there is no room behind it; 36 in leaves 6 in, "
  "42 in leaves 12 in, and 60 in is where a guest can sit while someone walks past. Clearing the table edge "
  "takes 30 in.",
  note("dining-chair-pullout.csv", 14, "/pages/dining-chair-pullout")),
 "sectionals": (
  "A five-seat L-shaped sectional runs 120 in on the long side and 90 in on the chaise, so plan 132 in of "
  "wall and a 162 in deep room once the 24 in coffee table and 30 in walkway are counted. Leave 18 in "
  "between sofa and table.",
  note("sofa-seat-room.csv", 10, "/pages/sofa-sizes")),
 "bed-frames": (
  "A queen mattress measures 60 x 80 in; with 2 in rails and a 3 in headboard the frame is 64 x 83 in. "
  "Allow 30 in on each side to walk and 36 in at the foot, so a queen bed needs a room of at least "
  "124 x 119 in.",
  note("mattress-sizes.csv", 9, "/pages/mattress-sizes")),
 "kitchen-islands-carts": (
  "An island plus one run needs a 42 in work aisle for one cook, 48 in for two. Add counter seating and it "
  "becomes 12 in of overhang plus 44 in for the seat zone, or 60 in where someone walks behind the stools.",
  note("kitchen-island-aisle.csv", 10, "/pages/kitchen-island-aisle-width")),
 "bar-stools": (
  "Seat height sits 10 to 12 in below the counter: 24 to 26 in at a 36 in kitchen counter, 28 to 30 in at a "
  "42 in bar. A 26 in stool at a 42 in bar leaves a 16 in gap and reads as a child seat.",
  note("bar-stool-height.csv", 13, "/pages/bar-stool-height")),
 "tv-stands-and-media": (
  "A 65 in screen is 56.7 in wide and wants 78 in of viewing distance at the immersive angle, 106 in at "
  "SMPTE 30 degrees. With a 38 in sofa and 24 in walkway the room needs about 168 in of depth; hang the "
  "centre 42 in high.",
  note("tv-viewing-distance.csv", 8, "/pages/tv-size-viewing-distance")),
 "rugs": (
  "An 84 in three-seat sofa takes a rug at least 100 in wide, 8 in past each end, and 56 in deep so 18 in "
  "sits in front of the seat. Under a 72 x 36 in dining table allow 24 in beyond every edge: 120 x 84 in.",
  note("rug-size-room.csv", 14, "/pages/rug-sizes")),
 "home-office-desks": (
  "A 48 x 24 in desk is the standard home-office size. Allow 42 in behind it for chair pull-out and 36 in "
  "to walk past, so the room needs about 102 in of depth; a 60 x 30 in deep work desk needs 108 in.",
  note("desk-chair-clearance.csv", 8, "/pages/desk-chair-clearance")),
 "apartment-sofas": (
  "An apartment sofa is 74 in wide and 34 in deep. With 6 in at each end and a 36 in walkway it needs 86 in "
  "of wall, and 106 in of room depth once a 24 in coffee table and 18 in gap are counted.",
  note("sofa-seat-room.csv", 10, "/pages/sofa-sizes")),
}

bad = [(h, len(t.split())) for h, (t, _) in BLOCKS.items() if not (40 <= len(t.split()) <= 60)]
print("word-count outliers:", bad)

q = '{ collections(first: 20, query: %s) { nodes { id handle } } }' % json.dumps(
    " OR ".join("handle:%s" % h for h in BLOCKS))
ids = {n["handle"]: n["id"] for n in gql(q)["collections"]["nodes"]}
missing = [h for h in BLOCKS if h not in ids]
print("missing handles:", missing)

mf = []
for handle, (block, nt) in BLOCKS.items():
    if handle not in ids:
        continue
    mf.append({"ownerId": ids[handle], "namespace": "custom", "key": "answer_block",
               "type": "multi_line_text_field", "value": block})
    mf.append({"ownerId": ids[handle], "namespace": "custom", "key": "answer_note",
               "type": "multi_line_text_field", "value": nt})

r = gql("""mutation($m: [MetafieldsSetInput!]!) {
             metafieldsSet(metafields: $m) { metafields { key } userErrors { field message } } }""", {"m": mf})
print("userErrors:", r["metafieldsSet"]["userErrors"])
print("written:", len(r["metafieldsSet"]["metafields"]))
for handle, (block, _) in BLOCKS.items():
    print("  %-22s %d words" % (handle, len(block.split())))
