# -*- coding: utf-8 -*-
"""Batch 3: six more collection answer blocks (office, bedside, sideboard, kitchen, laundry, nursery)."""
import io, json, time, urllib.parse, urllib.request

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
        headers={"X-Shopify-Access-Token": TOK, "Content-Type": "application/json"}), timeout=60).read())
    if "errors" in r:
        raise RuntimeError(json.dumps(r["errors"])[:400])
    return r["data"]


def note(table, rows, page, date):
    return ("Inches unless stated, cm in brackets. Source: ReeWii Open Data, %s (%d rows, v2.2.0, "
            "concept DOI 10.5281/zenodo.25243603), table page %s; verified %s." % (table, rows, page, date))


BLOCKS = {
 "office": (
  "A standard home desk is 48 in wide, 24 in deep and 30 in high. Leave 42 in behind it for the chair to "
  "roll back, then 36 in of walkway: a one-desk office needs about 102 in of floor from wall to wall.",
  note("desk-chair-clearance.csv", 8, "/pages/desk-chair-clearance", "2026-12-15")),
 "bedside-tables": (
  "With a queen bed whose mattress top sits 30 in off the floor, a nightstand should stand 28 to 32 in "
  "high, about 22 in wide and 16 in deep, set close to the mattress so it falls inside a 24 in reach "
  "from the pillow.",
  note("nightstand-height.csv", 9, "/pages/nightstand-height", "2026-12-15")),
 "sideboards": (
  "A sideboard for a six-seat dining room is around 60 in long, 16 in deep and 34 in high. Keep 36 in "
  "clear in front for serving and another 36 in for the walkway, so the wall it stands on wants about "
  "88 in.",
  note("sideboard-depth.csv", 8, "/pages/sideboard-depth", "2026-12-15")),
 "kitchen": (
  "Keep 42 in between a kitchen island and the run behind it for one cook, 48 in where two people work "
  "at once. A 24 in deep island with two 42 in aisles needs 108 in of room width; add stool seating and "
  "it grows to about 122 in.",
  note("kitchen-island-aisle.csv", 10, "/pages/kitchen-island-aisle-width", "2026-12-15")),
 "bath-laundry": (
  "A front-load washer is 27 in wide and 30 in deep. Add 1 in at each side and 6 in behind, and the "
  "closet needs 29 in of clear width; keep 36 in in front for the door, so the alcove runs 72 in deep.",
  note("laundry-clearance.csv", 13, "/pages/laundry-clearance", "2026-12-16")),
 "baby-nursery": (
  "Set a crib either flush to the wall or at least 10 in clear of it, because a 2 to 9 in gap is an "
  "entrapment risk. A 28 by 52 in crib with 36 in of aisle needs roughly 64 in by 88 in of free floor.",
  note("crib-clearance.csv", 13, "/pages/crib-clearance", "2026-12-16")),
}

q = '{ collections(first: 10, query: %s) { nodes { id handle } } }' % json.dumps(" OR ".join("handle:%s" % h for h in BLOCKS))
ids = {n["handle"]: n["id"] for n in gql(q)["collections"]["nodes"]}
print("resolved:", sorted(ids))
mf = []
for handle, (blk, nt) in BLOCKS.items():
    if handle not in ids:
        print("MISSING", handle)
        continue
    mf.append({"ownerId": ids[handle], "namespace": "custom", "key": "answer_block", "type": "multi_line_text_field", "value": blk})
    mf.append({"ownerId": ids[handle], "namespace": "custom", "key": "answer_note", "type": "multi_line_text_field", "value": nt})
r = gql("""mutation($m: [MetafieldsSetInput!]!) { metafieldsSet(metafields: $m) { userErrors { message } } }""", {"m": mf})
print("userErrors:", r["metafieldsSet"]["userErrors"])
for h, (blk, _) in BLOCKS.items():
    print("  %-16s %2d words" % (h, len(blk.split())))
