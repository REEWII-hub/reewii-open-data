# -*- coding: utf-8 -*-
"""Batch 4: cover the last unused tables (dresser / laundry / crib / doorway / clearances)."""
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
 "bedroom-storage": (
  "A double dresser is 48 in wide and 19 in deep. Each drawer pulls out 22 in, so leave 30 in in front "
  "to walk past, and the room needs 71 in of depth. Side clearance is 12 in, or 24 in beside a tall chest.",
  note("dresser-clearance.csv", 8, "/pages/dresser-clearance")),
 "bath-and-laundry": (
  "A washer and dryer side by side need a 58 in wide alcove and 66 in of depth: 6 in behind for hoses and "
  "30 in of door swing in front. A single unit fits 32 x 66 in, and stacking halves the width to 32 in.",
  note("laundry-clearance.csv", 13, "/pages/laundry-clearance")),
 "kids-furniture": (
  "A crib is 28 x 52 in and safe flush to the wall. A gap of 2 to 9 in is the entrapment band, so it is "
  "either under 2 in or past 9 in. A 36 in aisle on the open side makes a 10 x 10 ft nursery work.",
  note("crib-clearance.csv", 13, "/pages/crib-clearance")),
 "modern-entryway-furniture": (
  "A three-seat sofa will not pass a 30 in door: on its side it needs 36 in of passable width against the "
  "30 in opening. A two-seat sofa needs 34 in, so it clears a 36 in door by 2 in. Measure the door first.",
  note("doorway-stair-clearance.csv", 12, "/pages/doorway-stair-clearance")),
 "benches": (
  "A bench on a circulation route needs 36 in of clear width left beside it, and anything wall-mounted "
  "between 27 in and 80 in may project only 4 in. A seated position beside it wants 30 x 48 in of floor.",
  note("furniture-clearances.csv", 23, "/pages/furniture-clearance-dimensions")),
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
    print("  %-28s %d words" % (h, len(blk.split())))
