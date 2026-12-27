# -*- coding: utf-8 -*-
"""答案块第七批（batch 11）：照明四类 + 餐边/卧室套组 + 厨房收纳 + 柜类两个。数字全部对回 CSV。
用法: python scripts\\write_answer_blocks_batch11.py [inspect|apply]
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
 ("room-lights",
  "Recessed general lighting is spaced at half the ceiling height: 48 in apart at an 8 ft ceiling, 54 in at "
  "9 ft and 60 in at 10 ft, measured centre to centre. Keep the first row 18 to 24 in off the wall so the "
  "beam lands on the floor, not the paintwork.",
  "lighting-placement.csv", "/pages/lighting-placement"),

 ("ceiling-lights",
  "A pendant over a 36 in island countertop hangs 30 to 36 in above it, which puts the bottom at 66 to 72 in "
  "off the floor. Space pendants 26 to 30 in apart, keep 12 in from the island end, and add 3 in per foot of "
  "ceiling above 8 ft.",
  "lighting-placement.csv", "/pages/lighting-placement"),

 ("floor-table-lamps",
  "Bedside light sits 48 to 60 in above the floor, or 30 to 36 in above the mattress top, so a table lamp plus "
  "its shade has to finish inside that band. Anything taller throws the pool of light above the pillow and "
  "leaves the book page dark.",
  "lighting-placement.csv", "/pages/lighting-placement"),

 ("outdoor-lighting",
  "An entry sconce goes 66 to 72 in above the floor and 6 to 12 in out from the door casing, on the latch side, "
  "so it lights the lock instead of the panel. Two fixtures on a double door keep the same spacing on both "
  "jambs.",
  "lighting-placement.csv", "/pages/lighting-placement"),

 ("landscape-lighting",
  "A spotlight aimed at a facade is set back 0.5774 times the drop from the lamp to the point it lights, so a "
  "4.5 ft drop puts it 2.6 ft out and strikes the wall at 30 degrees instead of raking it.",
  "lighting-placement.csv", "/pages/lighting-placement"),

 ("dining-table-sets",
  "A 72 by 36 in rectangular table seats six, and eight with the ends used, on 24 in per seat. Add 36 in of "
  "pull-out and 44 in of walkway behind, which wants a room 144 in long by 108 in wide.",
  "dining-table-room.csv", "/pages/dining-table-sizes"),

 ("bedroom-sets",
  "A queen measures 60 by 80 in and needs 108 by 104 in once 24 in aisles are counted on both sides and at "
  "the foot. A 12 by 12 ft room clears that with 36 in of slack across and 40 in along.",
  "bedroom-circulation.csv", "/pages/bedroom-circulation"),

 ("kitchen-storage",
  "Storage plus one working run needs a 42 in aisle with one cook, and 48 in with two. An island 24 in deep "
  "keeps the room span at 108 in, so tall pantry carcasses have to earn their width against that aisle.",
  "kitchen-island-aisle.csv", "/pages/kitchen-island-aisle-width"),

 ("cabinets",
  "A shelf run 15 in deep behind sliding doors takes 17 in of footprint, because the leaves travel inside the "
  "frame. Folded clothes want 14 to 16 in of shelf, shoes 12 in, so 15 in covers both without eating floor in "
  "front.",
  "wardrobe-closet-depth.csv", "/pages/closet-depth-sizes"),

 ("storage-cabinets-and-lockers-cat2",
  "A wardrobe with sliding doors keeps a 36 in opening, 24 in of hanging depth inside and a 26 in footprint, "
  "since nothing swings out. That is what makes it work in a garage or hallway where a hinged leaf would block "
  "the route.",
  "wardrobe-closet-depth.csv", "/pages/closet-depth-sizes"),
]

bad = [(h, len(t.split())) for h, t, _, _ in BLOCKS if not (40 <= len(t.split()) <= 60)]
for h, t, tbl, pg in BLOCKS:
    print("  %-38s %2d words  %-24s %2d rows  %s" % (h[:38], len(t.split()), tbl, len(rows_of(tbl)), pg))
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
