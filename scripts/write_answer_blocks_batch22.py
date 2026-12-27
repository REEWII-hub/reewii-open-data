# -*- coding: utf-8 -*-
"""答案块第十六批（batch 20）：客厅椅、办公桌两处、装饰照明、镜墙、吊灯、波西米亚卧室、
丝绒沙发、玄关家具、床尾凳。全部对回现有 25 张表。
用法: python scripts\\write_answer_blocks_batch20.py [inspect|apply]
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
 ("picture-frames",
  "Above an 84 in sofa whose back is 32 in high, a 30 in frame hangs 8 in above it with its centre at 55 in — 2 in "
  "below the 57 in museum line — and runs 56 to 63 in wide.",
  "wall-art-height.csv", "/pages/wall-art-hanging-height"),

 ("home-d-cor-frames-and-albums",
  "A grid of six 12 in frames on a hallway wall centres at 57 in, in two rows of three, because that line is the one "
  "height that works standing and sitting. A single 24 in piece in the same hall also centres at 57.",
  "wall-art-height.csv", "/pages/wall-art-hanging-height"),

 ("home-wall-decor",
  "Above a 48 in mantel a 30 in piece centres at 71 in — 14 in above the museum line — with 8 in of wall between "
  "art and mantel, and runs 40 to 45 in wide. That is why mantel art breaks the 57 in rule.",
  "wall-art-height.csv", "/pages/wall-art-hanging-height"),

 ("living-room-cozy",
  "With an L-shaped sectional 100 in wide and 90 in deep, the coffee table runs 50 to 67 in long and 30 in deep, and "
  "the room needs 162 in front to back once the 18 in gap and 24 in walkway are counted.",
  "coffee-table-room.csv", "/pages/coffee-table-sizes"),

 ("standard-bed-frames-platform",
  "A platform frame adds 2 in a side and 3 in at the head to a queen mattress, so the frame is 64 by 83 in, and the "
  "room still needs 124 by 119 in to keep the 30 in walkway and 36 in foot clearance.",
  "mattress-sizes.csv", "/pages/mattress-sizes"),

 ("modern-office-chair",
  "A chair needs 42 in of pull-out behind a 48 in desk and 36 in more for a passage, so the smallest home-office "
  "depth is 102 in with the desk top at 30 in. Two people at one 60 in desk get 30 in each.",
  "desk-chair-clearance.csv", "/pages/desk-chair-clearance"),

 ("modern-home-office-furniture",
  "A corner L-desk 60 by 60 in takes a 138 in room depth because the 42 in pull-out and 36 in passage stack against "
  "the short leg, and it needs 36 in of knee clearance. A straight 48 in desk needs only 102 in.",
  "desk-chair-clearance.csv", "/pages/desk-chair-clearance"),

 ("wall-mounted-mirrors",
  "Above a 60 in console 30 in high, a 30 in mirror centres at 52 in with 7 in of wall below it, 5 in under the "
  "museum line, and runs 40 to 45 in wide. A hallway mirror with no furniture goes to 57 in instead.",
  "wall-art-height.csv", "/pages/wall-art-hanging-height"),

 ("massage-sofas",
  "A reclining sofa 88 in wide and 41 in deep needs 4 in behind its back to lie flat and 36 in of walkway in front, "
  "so the room runs 100 in wide and 81 in deep. With a coffee table it goes to 117 in deep.",
  "sofa-seat-room.csv", "/pages/sofa-sizes"),

 ("boho-living-room-furniture",
  "A five-seat L-sectional 120 in wide and 90 in deep needs a 132 in wall with 6 in at each end, 126 in of room "
  "depth, and 162 in once a coffee table is added. A straight five-seat at the same 120 in width needs only 76 in "
  "of depth.",
  "sofa-seat-room.csv", "/pages/sofa-sizes"),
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
