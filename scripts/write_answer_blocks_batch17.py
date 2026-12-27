# -*- coding: utf-8 -*-
"""答案块第十三批（batch 17）：单椅/餐位/吧凳/岛台推车/食品柜/酒柜/挂衣/高低床/儿童床品/书架。
数字全部对回 CSV。
用法: python scripts\\write_answer_blocks_batch17.py [inspect|apply]
"""
import csv, io, json, os, sys, urllib.parse, urllib.request

ROOT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data"
MODE = (sys.argv[1] if len(sys.argv) > 1 else "inspect").lower()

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
        raise RuntimeError(json.dumps(r["errors"])[:400])
    return r["data"]


def rows_of(table):
    with io.open(os.path.join(ROOT, "dist", "huggingface", "data", table), encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def note(table, page):
    return ("Inches unless stated, cm in brackets. Source: ReeWii Open Data, %s (%d rows, v2.4.0, "
            "concept DOI 10.5281/zenodo.25243603), table page %s; verified 2026-12-20."
            % (table, len(rows_of(table)), page))


BLOCKS = [
 ("accent-chairs",
  "Two armchairs facing each other over a coffee table want 62 in between them, so the table is 31 to 41 in "
  "once it is centred. Pull the pair closer and the same table has nowhere to leave a walkway.",
  "coffee-table-room.csv", "/pages/coffee-table-sizes"),

 ("seating-fordining",
  "A table edge 60 in off the wall is the first setting where both sides can be seated and still leave 36 in "
  "of route behind, which is why dining benches work against a wall and chairs do not. Below that, one side "
  "stays a shuffle.",
  "dining-chair-pullout.csv", "/pages/dining-chair-pullout"),

 ("bar-stools-and-counter-stools",
  "A 30 in stool at a 36 in counter leaves only a 6 in gap between seat and top, which is why that pairing reads "
  "as a low bench. A 36 in counter wants a 24 to 26 in seat for a 10 to 12 in gap.",
  "bar-stool-height.csv", "/pages/bar-stool-height"),

 ("kitchen-islands-carts",
  "An island with counter seating keeps 44 in for the seat zone and 16 in of passage behind occupied stools, so "
  "the room span goes from 122 in to 138 in once somebody is sitting down. Under 122 in, the stools have to "
  "tuck completely.",
  "kitchen-island-aisle.csv", "/pages/kitchen-island-aisle-width"),

 ("kitchen-pantry-cabinets",
  "A pantry run used as a passage needs 36 in of aisle on both sides of the walking line, 72 in in total, and "
  "that is a passage figure — nobody works in it, so it does not get the 42 in a kitchen aisle takes.",
  "kitchen-island-aisle.csv", "/pages/kitchen-island-aisle-width"),

 ("wine-cabinets",
  "A wall-length wine run at 96 in is 18 in deep and 34 in high, and it still wants 36 in of service floor in "
  "front, so a 90 in span is what the room has to give. Deeper cases do not buy storage here, they buy walkway "
  "loss.",
  "sideboard-depth.csv", "/pages/sideboard-depth"),

 ("coat-racks",
  "A 30 in door swinging into a walk-in removes 30 in from the aisle, so a 36 in aisle is left with 6 in of "
  "usable width while the door is open. That is why coat storage belongs on the wall the door misses.",
  "wardrobe-closet-depth.csv", "/pages/closet-depth-sizes"),

 ("bunk-beds",
  "A bunk guardrail has to stand 5 in above the mattress top and no opening in it may exceed 3.5 in, so a rail "
  "that looks decorative is a compliance item on the upper bunk. Both figures come from 16 CFR 1213, not from "
  "taste.",
  "furniture-clearances.csv", "/pages/furniture-clearance-dimensions"),

 ("kids-bedding",
  "A twin is 38 by 75 in and its frame runs 42 by 78 in, so a child's room works at 102 by 114 in with 30 in "
  "at the side and 36 in at the foot — the numbers to check before buying a loft bed.",
  "mattress-sizes.csv", "/pages/mattress-sizes"),

 ("boho-bookcases",
  "Mass-market paperbacks are 4.25 in deep and sit in about 5.3 in of shelf, so an 8 in carcass wastes 2.7 in "
  "of its depth. That is the size for a hallway run, where 44 in of room covers the shelf and a 36 in aisle.",
  "bookshelf-depth.csv", "/pages/bookshelf-depth-sizes"),
]

bad = [(h, len(t.split())) for h, t, _, _ in BLOCKS if not (40 <= len(t.split()) <= 60)]
for h, t, tbl, pg in BLOCKS:
    print("  %-38s %2d words  %-28s %2d rows  %s" % (h[:38], len(t.split()), tbl, len(rows_of(tbl)), pg))
if bad:
    print("OUT OF RANGE, abort:", bad)
    sys.exit(1)

q = '{ collections(first: 25, query: %s) { nodes { id handle title productsCount { count } ' \
    'blk: metafield(namespace: "custom", key: "answer_block") { value } } } }' % json.dumps(
        " OR ".join("handle:%s" % h for h, *_ in BLOCKS))
nodes = {n["handle"]: n for n in gql(q)["collections"]["nodes"]}
print("missing handles:", [h for h, *_ in BLOCKS if h not in nodes])
pgs = {p["handle"] for h, _, _, pg in BLOCKS for p in gql(
    '{ pages(first: 5, query: %s) { nodes { handle } } }' % json.dumps("handle:%s" % pg.replace("/pages/", "")))["pages"]["nodes"]}
print("missing pages:", sorted({pg.replace("/pages/", "") for _, _, _, pg in BLOCKS} - pgs))
for h, t, _, _ in BLOCKS:
    n = nodes.get(h)
    if n:
        print("  %-38s products %5d  block=%s" % (h[:38], n["productsCount"]["count"],
                                                  "EXISTS" if n["blk"] else "none"))

todo = [(h, t, tbl, pg) for h, t, tbl, pg in BLOCKS if h in nodes and not nodes[h]["blk"]]
print("to write:", len(todo))
if MODE != "apply":
    print("(inspect only)")
    sys.exit(0)

mf = []
for h, t, tbl, pg in todo:
    mf.append({"ownerId": nodes[h]["id"], "namespace": "custom", "key": "answer_block",
               "type": "multi_line_text_field", "value": t})
    mf.append({"ownerId": nodes[h]["id"], "namespace": "custom", "key": "answer_note",
               "type": "multi_line_text_field", "value": note(tbl, pg)})
r = gql("""mutation($m: [MetafieldsSetInput!]!) {
             metafieldsSet(metafields: $m) { metafields { key } userErrors { field message } } }""", {"m": mf})
print("userErrors:", r["metafieldsSet"]["userErrors"], "written:", len(r["metafieldsSet"]["metafields"]))
