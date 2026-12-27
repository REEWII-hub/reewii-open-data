# -*- coding: utf-8 -*-
"""答案块第四批：按 GA4 AI 落地流量挑 8 个尚无答案块的集合。
铁律：块内每个数字必须能逐格对回 dist/huggingface/data/<table>.csv，行数从 CSV 实数。
用法: python scripts\\write_answer_blocks_batch8.py [inspect|apply]
"""
import csv, io, json, os, re, sys, urllib.parse, urllib.request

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
        return [r for r in csv.DictReader(fh)]


def note(table, page):
    return ("Inches unless stated, cm in brackets. Source: ReeWii Open Data, %s (%d rows, v2.4.0, "
            "concept DOI 10.5281/zenodo.25243603), table page %s; verified 2026-12-20."
            % (table, len(rows_of(table)), page))


# (handle, 正文, 表文件, 数据页)
BLOCKS = [
 ("furniture",
  "A US home needs a 36 in clear route; a doorway can drop to 32 in. Beside a bed keep 24 in, or 30 in "
  "where two people pass, and 18 in at the foot. A sofa needs 14 to 18 in to its coffee table and a desk "
  "chair 30 in to roll back.",
  "furniture-clearances.csv", "/pages/furniture-clearance-dimensions"),

 ("sofa-tables",
  "An L-shaped sectional takes a 50 to 67 in coffee table on a 100 in long side, or 60 to 80 in on a 120 in "
  "side. Keep an 18 in gap to the seat and 24 in of walkway past the table, so the room runs 162 to 168 in "
  "deep.",
  "coffee-table-room.csv", "/pages/coffee-table-sizes"),

 ("console-and-sofa-tables",
  "Behind a 66 in apartment sofa a 33 to 44 in table fits a 100 in deep room; an 84 in three-seat sofa takes "
  "42 to 56 in and 104 in of depth. Both keep an 18 in gap to the seat and a 24 in walkway.",
  "coffee-table-room.csv", "/pages/coffee-table-sizes"),

 ("shoe-cabinets",
  "A 24 in deep shoe run on one wall of a 60 in closet leaves a 36 in aisle and works. Squeeze that aisle to "
  "30 in and it is tight; drop it to 24 in and the aisle is blocked. Two facing runs need 42 in between.",
  "closet-aisle.csv", "/pages/closet-aisle"),

 ("bedding-and-textiles-bedding-and-blankets",
  "A queen mattress is 60 by 80 in; its frame runs 64 by 83 in and needs a room of 124 by 119 in once you add "
  "a 30 in walkway beside and 36 in at the foot. A king adds 16 in of width and wants 140 in across.",
  "mattress-sizes.csv", "/pages/mattress-sizes"),

 ("home-bar-furniture",
  "A 42 in bar takes a 28 to 30 in stool and a 36 in counter a 24 to 26 in one, with knee clearance of 38 in "
  "and 32 in. A 30 in stool under a 36 in counter leaves only 6 in of gap and is too tall.",
  "bar-stool-height.csv", "/pages/bar-stool-height"),

 ("dining-and-kitchen",
  "A 60 by 36 in table seats six with 24 in per seat and 36 in of pull-out behind each chair; plan 132 by 108 "
  "in of room. A 72 by 36 in table seats six comfortably, eight with the ends used, in 144 by 108 in.",
  "dining-table-room.csv", "/pages/dining-table-sizes"),

 ("armchairs-ottomans",
  "A pair of armchairs 62 in across takes a 31 to 41 in coffee table, 24 in deep and 16 in tall, held 18 in "
  "off the seats. Add the 24 in walkway and the group needs 102 in of room depth.",
  "coffee-table-room.csv", "/pages/coffee-table-sizes"),
]

bad = [(h, len(t.split())) for h, t, _, _ in BLOCKS if not (40 <= len(t.split()) <= 60)]
for h, t, tbl, _ in BLOCKS:
    print("  %-42s %2d words  %-28s %3d rows" % (h[:42], len(t.split()), tbl, len(rows_of(tbl))))
if bad:
    print("OUT OF RANGE, abort:", bad)
    sys.exit(1)

q = '{ collections(first: 20, query: %s) { nodes { id handle title productsCount { count } ' \
    'blk: metafield(namespace: "custom", key: "answer_block") { value } } } }' % json.dumps(
        " OR ".join("handle:%s" % h for h, *_ in BLOCKS))
nodes = {n["handle"]: n for n in gql(q)["collections"]["nodes"]}
missing = [h for h, *_ in BLOCKS if h not in nodes]
print("missing handles:", missing)
for h, t, _, _ in BLOCKS:
    n = nodes.get(h)
    if n:
        print("  %-42s products %5d  block=%s" % (h[:42], n["productsCount"]["count"],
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
