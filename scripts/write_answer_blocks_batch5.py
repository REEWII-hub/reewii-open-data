# -*- coding: utf-8 -*-
"""Batch 5: cover high-traffic hub collections that still map to a published table."""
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
    r = json.loads(urllib.request.urlopen(urllib.request.Request(
        "https://%s/admin/api/%s/graphql.json" % (SHOP, VER), data=json.dumps({"query": q, "variables": v or {}}).encode(),
        headers={"X-Shopify-Access-Token": TOK, "Content-Type": "application/json"}), timeout=90).read())
    if "errors" in r:
        raise RuntimeError(json.dumps(r["errors"])[:400])
    return r["data"]


def note(table, rows, page):
    return ("Inches unless stated, cm in brackets. Source: ReeWii Open Data, %s (%d rows, v2.2.0, "
            "concept DOI 10.5281/zenodo.25243603), table page %s; verified 2026-12-20." % (table, rows, page))


BLOCKS = {
 "bed-bedside-table-sets": (
  "A nightstand lands within 2 in of the mattress top. A queen sets that top at 30 in, so the table runs "
  "28 to 32 in tall, 22 in wide and 16 in deep. A king wants 29 to 33 in and 24 in of width; a low "
  "platform bed drops to 18 to 22 in.",
  note("nightstand-height.csv", 9, "/pages/nightstand-height")),
 "bed-frame-andbase": (
  "A frame adds 4 in to mattress width and 3 in to length: a queen mattress is 60 x 80 in, so the frame "
  "runs 64 x 83 in. Plan a 124 x 119 in room for a 30 in walkway at the side and 36 in at the foot, and "
  "a king needs 140 x 119 in.",
  note("mattress-sizes.csv", 9, "/pages/mattress-sizes")),
 "kitchen-dining-room-tables": (
  "Room size follows the table, not the chair count. A 60 x 36 in rectangular table that seats six needs "
  "132 x 108 in of room once 24 in per seat and a 36 in pull-out are counted; adding the 44 in walkway "
  "behind the chairs brings it to 148 x 124 in.",
  note("dining-table-room.csv", 12, "/pages/dining-table-sizes")),
 "shop-living-room": (
  "A three-seat sofa is 84 in wide and 38 in deep. Keep 36 in of walkway in front, 6 in at the ends, and "
  "18 in between the sofa and a coffee table, which puts the room at 96 in wide and 110 in deep. A "
  "sectional moves that to 132 x 162 in.",
  note("sofa-seat-room.csv", 10, "/pages/sofa-sizes")),
 "living-room": (
  "Coffee table length runs half to two-thirds of the sofa: 42 to 56 in for an 84 in three-seater, with "
  "the top within 4 in of an 18 in seat height. Leave an 18 in gap to the sofa and 24 in of walkway "
  "behind, so the room needs 104 in of depth.",
  note("coffee-table-room.csv", 10, "/pages/coffee-table-sizes")),
 "shop-storage": (
  "Storage works when the aisle beside it clears 36 in. One 24 in rod plus a 36 in aisle needs 60 in of "
  "closet width; two facing rods at 24 in each need 90 in, or 42 in between them. Below 30 in the aisle "
  "is tight, and at 24 in it is blocked.",
  note("closet-aisle.csv", 15, "/pages/closet-aisle")),
 "storage-cabinets-and-lockers": (
  "A reach-in cabinet needs 24 in of clear interior depth, or 22 in at the minimum, with a 60 in rod "
  "height and a 14 in shelf. Sliding doors add 2 in inside the frame and no floor space; a 30 in hinged "
  "door needs 30 in of swing in front.",
  note("wardrobe-closet-depth.csv", 12, "/pages/closet-depth-sizes")),
 "shop-bedroom": (
  "Size the bedroom around the mattress, not the bed you saw in a photo. A queen is 60 x 80 in and wants "
  "a 124 x 119 in room, a full drops to 118 x 114 in, and a king needs 140 x 119 in. Below that the "
  "walkway, not the bed, is what fails.",
  note("mattress-sizes.csv", 9, "/pages/mattress-sizes")),
}

bad = [(h, len(t.split())) for h, (t, _) in BLOCKS.items() if not (40 <= len(t.split()) <= 60)]
print("word-count outliers:", bad)

q = '{ collections(first: 20, query: %s) { nodes { id handle } } }' % json.dumps(
    " OR ".join("handle:%s" % h for h in BLOCKS))
ids = {n["handle"]: n["id"] for n in gql(q)["collections"]["nodes"]}
print("missing:", [h for h in BLOCKS if h not in ids])

mf = []
for h, (blk, nt) in BLOCKS.items():
    if h not in ids:
        continue
    mf.append({"ownerId": ids[h], "namespace": "custom", "key": "answer_block",
               "type": "multi_line_text_field", "value": blk})
    mf.append({"ownerId": ids[h], "namespace": "custom", "key": "answer_note",
               "type": "multi_line_text_field", "value": nt})

if mf:
    r = gql("""mutation($m: [MetafieldsSetInput!]!) {
                 metafieldsSet(metafields: $m) { metafields { key } userErrors { field message } } }""", {"m": mf})
    print("userErrors:", r["metafieldsSet"]["userErrors"], "written:", len(r["metafieldsSet"]["metafields"]))
for h, (blk, _) in BLOCKS.items():
    print("  %-30s %d words" % (h, len(blk.split())))
