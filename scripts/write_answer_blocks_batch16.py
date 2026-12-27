# -*- coding: utf-8 -*-
"""答案块第十二批（batch 16）：床/床架/床头柜/斗柜/茶几/餐桌/办公椅/书柜两个/洗衣组合。
数字全部对回 CSV。
用法: python scripts\\write_answer_blocks_batch16.py [inspect|apply]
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
 ("beds",
  "A king mattress is 76 by 80 in and its frame runs 80 by 83 in, so a king bed needs a room 140 by 119 in "
  "with 30 in at the side and 36 in at the foot. That is the size most people under-buy.",
  "mattress-sizes.csv", "/pages/mattress-sizes"),

 ("bed-frames",
  "A platform or Japandi frame keeps its rail 12 to 16 in high, which drops the mattress top and changes every "
  "nightstand and lamp height above it. Buy the frame first, then set the bedside furniture to the new line.",
  "furniture-clearances.csv", "/pages/furniture-clearance-dimensions"),

 ("nightstands",
  "A nightstand top sits within 2 in either way of the mattress surface, never above it, and in a room under 120 "
  "sq ft beside a queen it narrows to 16 or 18 in wide — the depth stays, the width gives.",
  "furniture-clearances.csv", "/pages/furniture-clearance-dimensions"),

 ("dressers",
  "Drawers need 24 in of clear floor at the lowest and 30 in as the working number, measured from the drawer "
  "face rather than the wall, which is why a dresser in a 36 in gap ends up half-open. Measure the gap before "
  "the dresser, not after it arrives.",
  "furniture-clearances.csv", "/pages/furniture-clearance-dimensions"),

 ("coffee-tables",
  "The sofa-to-coffee-table gap runs 14 in at the minimum and 18 in as the working figure, so knees clear the "
  "top. Below 14 in the table becomes a footrest, and above 18 in the table stops being reachable from the "
  "seat.",
  "furniture-clearances.csv", "/pages/furniture-clearance-dimensions"),

 ("dining-tables",
  "A 60 in round table seats six and eight at a push, on 24 in per seat, with 36 in of pull-out and 44 in "
  "behind; the room is 132 in across, or 148 in once a walkway runs behind the chairs on one side.",
  "dining-table-room.csv", "/pages/dining-table-sizes"),

 ("office-chairs",
  "A desk chair needs 42 in of pull-out and 36 in of passage behind it, and that is measured from the desk "
  "edge, so the same chair in the same office can be fine on one wall and cramped on the other.",
  "desk-chair-clearance.csv", "/pages/desk-chair-clearance"),

 ("bookcases",
  "Hardcovers run 6.5 in deep and need 7.5 in of usable shelf inside a 9 in carcass, with 1 in behind for the "
  "deepest item; add a 36 in aisle and the bookcase wants 45 in of room, and anything shallower wastes the "
  "rest of it.",
  "bookshelf-depth.csv", "/pages/bookshelf-depth-sizes"),

 ("storage-shelving-and-bookcases",
  "Magazines are 8.5 in deep, so a shelf takes 9.5 in of shelf depth inside a 12 in unit and still keeps 1 in "
  "behind. Built at 8 in, the same shelf tilts the stack forward. Add 36 in of aisle and the run wants 48 in "
  "of room.",
  "bookshelf-depth.csv", "/pages/bookshelf-depth-sizes"),

 ("laundry-hamper",
  "A washer and dryer pair needs 57 in of width and 72 in of depth, since the units are 27 by 30 and take 1 in "
  "between plus 6 in behind. A 60 in deep alcove comes up 6 in short.",
  "laundry-clearance.csv", "/pages/laundry-clearance"),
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
