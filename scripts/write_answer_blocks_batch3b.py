# -*- coding: utf-8 -*-
"""Batch 3: 7 more answer blocks (bathroom / wardrobe / bookcase / console / bedroom / mirror / curtain)."""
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
 "bathroom-vanities": (
  "A 48 in double vanity in a 6 x 9 ft bath leaves 54 in of floor once a 32 in door swing is taken out, "
  "above the 48 in a turning wheelchair needs. In a 4 x 6 ft powder room a 36 in vanity leaves 27 in.",
  note("bathroom-vanity-clearance.csv", 10, "/pages/bathroom-vanity-clearance")),
 "wardrobes": (
  "A 24 in deep wardrobe with sliding doors needs 26 in of floor and no swing. A 30 in hinged door swings "
  "the full 30 in, so the same closet takes 54 in and leaves 6 in of aisle inside a walk-in.",
  note("wardrobe-closet-depth.csv", 12, "/pages/closet-depth-sizes")),
 "bookcases": (
  "A standard bookcase is 10 in deep inside, but a 6.5 in hardcover only uses 7.5 in of it. Plan 36 in of "
  "aisle in front, or 42 in where someone turns, which puts the room depth at 46 in.",
  note("bookshelf-depth.csv", 10, "/pages/bookshelf-depth-sizes")),
 "console-tables": (
  "An entry console is 14 in deep and 36 in long, and it wants a 36 in service zone in front plus 36 in of "
  "walkway, so the wall run is 86 in. Dining sideboards step up to 16 in deep and 60 in long.",
  note("sideboard-depth.csv", 8, "/pages/sideboard-depth")),
 "bedroom-furniture": (
  "A queen bed needs 132 x 116 in with 36 in aisles on both sides; in a 10 x 10 ft room that misses by "
  "12 in, and 24 in secondary aisles are what make it fit. A king in the same room misses by 4 in.",
  note("bedroom-circulation.csv", 15, "/pages/bedroom-circulation")),
 "mirrors": (
  "A mirror over a 60 in console hangs with its centre 52 in off the floor, 7 in above the top. Above an "
  "84 in sofa the same rule puts the centre at 55 in; a bare hallway wall uses the museum 57 in.",
  note("wall-art-height.csv", 10, "/pages/wall-art-hanging-height")),
 "curtains": (
  "A 60 in window takes a 72 in rod, 6 in past each side, with 72 in panels. The stack sits 22 in back on "
  "each side, and the rod runs 4 in above the frame at 64 in, leaving 32 in to a 96 in ceiling.",
  note("curtain-rod-length.csv", 9, "/pages/curtain-rod-length")),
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

r = gql("""mutation($m: [MetafieldsSetInput!]!) {
             metafieldsSet(metafields: $m) { metafields { key } userErrors { field message } } }""", {"m": mf})
print("userErrors:", r["metafieldsSet"]["userErrors"], "written:", len(r["metafieldsSet"]["metafields"]))
for h, (blk, _) in BLOCKS.items():
    print("  %-22s %d words" % (h, len(blk.split())))
