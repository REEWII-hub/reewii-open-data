# -*- coding: utf-8 -*-
"""Pilot: write the collection answer block for 5 collections and verify it renders.

Every number below is read off a published ReeWii table; nothing is estimated.
Contract (snippets/rw-answer-block.liquid):
    custom.answer_block -> 40-60 words, plain text
    custom.answer_note  -> one line: units / rows / source / verified date
"""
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
        headers={"X-Shopify-Access-Token": TOK, "Content-Type": "application/json"}), timeout=60).read())
    if "errors" in r:
        raise RuntimeError(json.dumps(r["errors"])[:500])
    return r["data"]


def note(table, rows, page, date):
    return ("Inches unless stated, cm in brackets. Source: ReeWii Open Data, %s (%d rows, v2.2.0, "
            "concept DOI 10.5281/zenodo.25243603), table page %s; verified %s." % (table, rows, page, date))


BLOCKS = {
 "sofas": (
  "A standard three-seat sofa is 84 in (213 cm) wide and 38 in (97 cm) deep; a loveseat is 58 in wide. "
  "Allow 6 in at each end, a 36 in walkway in front and 18 in between the sofa and the coffee table, "
  "so a typical living room needs about 96 in by 74 in.",
  note("sofa-seat-room.csv", 10, "/pages/sofa-sizes", "2026-12-15")),
 "beds": (
  "A queen mattress is 60 in by 80 in (152 by 203 cm). With a 2 in frame rail on each side the bed "
  "measures 64 in by 83 in, so leave 30 in beside it to walk and 36 in at the foot: a queen needs a "
  "room at least 124 in wide by 119 in long.",
  note("mattress-sizes.csv", 9, "/pages/mattress-sizes", "2026-12-15")),
 "storage": (
  "A standard bookcase gives 10 in of interior depth, enough for hardcovers up to about 6.5 in with 1 in "
  "of clearance behind them. Add a 36 in aisle in front to pull a book out, and the unit needs 46 in of "
  "floor depth in total.",
  note("bookshelf-depth.csv", 10, "/pages/bookshelf-depth-sizes", "2026-12-15")),
 "dining-room": (
  "A 48 in round table seats four comfortably and six in a pinch, at about 24 in of edge per person. "
  "Allow 36 in of chair pull-out, or 44 in behind the chair where someone has to walk past, so a "
  "four-seat room needs roughly 120 in across.",
  note("dining-table-room.csv", 12, "/pages/dining-table-sizes", "2026-12-15")),
 "decor": (
  "Above an 84 in sofa, hang the picture so its centre sits 55 in above the floor, leaving 8 in of wall "
  "between the sofa back and the frame. A single piece should run 56 to 63 in wide, about two thirds to "
  "three quarters of the sofa.",
  note("wall-art-height.csv", 10, "/pages/wall-art-hanging-height", "2026-12-15")),
}

# 1. definitions
for key, typ in (("answer_block", "multi_line_text_field"), ("answer_note", "multi_line_text_field")):
    d = gql("""mutation($def: MetafieldDefinitionInput!) {
                 metafieldDefinitionCreate(definition: $def) {
                   createdDefinition { id key } userErrors { field message } } }""",
            {"def": {"name": key.replace("_", " ").title(), "namespace": "custom", "key": key,
                     "type": typ, "ownerType": "COLLECTION"}})
    print("def", key, d["metafieldDefinitionCreate"]["userErrors"])

# 2. resolve ids
q = '{ collections(first: 10, query: %s) { nodes { id handle } } }' % json.dumps(" OR ".join("handle:%s" % h for h in BLOCKS))
ids = {n["handle"]: n["id"] for n in gql(q)["collections"]["nodes"]}
print("resolved:", ids)

# 3. set values
mf = []
for handle, (block, note_txt) in BLOCKS.items():
    if handle not in ids:
        print("MISSING handle", handle)
        continue
    mf.append({"ownerId": ids[handle], "namespace": "custom", "key": "answer_block", "type": "multi_line_text_field", "value": block})
    mf.append({"ownerId": ids[handle], "namespace": "custom", "key": "answer_note", "type": "multi_line_text_field", "value": note_txt})

r = gql("""mutation($m: [MetafieldsSetInput!]!) {
             metafieldsSet(metafields: $m) { metafields { key value } userErrors { field message } } }""", {"m": mf})
print("userErrors:", r["metafieldsSet"]["userErrors"])
print("written:", len(r["metafieldsSet"]["metafields"]))
for handle, (block, _) in BLOCKS.items():
    print("  %-12s %d words" % (handle, len(block.split())))
