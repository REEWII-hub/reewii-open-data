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
 ("living-room-chairs-and-seating",
  "A pair of armchairs 62 in wide takes a coffee table 31 to 41 in long and 24 in deep, with 18 in of gap and 24 in "
  "of walkway, so the setting runs 102 in front to back. Table top sits 16 in up.",
  "coffee-table-room.csv", "/pages/coffee-table-sizes"),

 ("glam-home-office-desks",
  "A 60 in desk 30 in deep needs 42 in behind the chair to push back and 36 in more for a walking passage, which "
  "puts the minimum room depth at 108 in with an 18 in knee space. Desk top at 30 in.",
  "desk-chair-clearance.csv", "/pages/desk-chair-clearance"),

 ("traditional-home-office-furniture",
  "An executive desk 72 by 36 in takes 42 in of chair pull-out and 36 in of passage, so the run front to back is "
  "114 in, with 22 in of knee room and the top at 30 in. Two people sharing it want 30 in each.",
  "desk-chair-clearance.csv", "/pages/desk-chair-clearance"),

 ("home-decor-lighting",
  "Recessed downlights space at half the ceiling height apart — 48 in at 8 ft, 54 in at 9 ft, 60 in at 10 ft — and "
  "wash walls from 18 to 24 in out, 36 to 48 in apart.",
  "lighting-placement.csv", "/pages/lighting-placement"),

 ("wall-mirrors-1",
  "A wall mirror in a bathroom has to leave the 60 in turning circle clear, and anything hung over a route stays "
  "within 4 in of the wall between 27 and 80 in above the floor. Shelf reach caps at 48 in.",
  "furniture-clearances.csv", "/pages/furniture-clearance-dimensions"),

 ("lighting-chandeliers-and-pendants",
  "An island pendant hangs 30 to 36 in above the countertop, or 66 to 72 in above the floor, with 26 to 30 in "
  "between pendants and 12 in from the island end; add 3 in per foot of ceiling over 8 ft.",
  "lighting-placement.csv", "/pages/lighting-placement"),

 ("boho-bedroom-furniture",
  "A queen bed with 36 in aisles on both sides and at the foot needs 132 by 116 in of room; drop to the 24 in "
  "secondary aisle and it needs 108 by 104, which is why 10 by 10 rooms fail.",
  "bedroom-circulation.csv", "/pages/bedroom-circulation"),

 ("velvet-sofas",
  "A 84 in velvet sofa 38 in deep wants a 96 in wall — 6 in at each end — and 36 in of walkway in front, so the "
  "room depth lands at 74 in, or 110 in with a coffee table.",
  "sofa-seat-room.csv", "/pages/sofa-sizes"),

 ("boho-entryway-furniture",
  "An entry console 36 in wide, 14 in deep and 30 in high keeps 36 in of floor clear in front of it, so the wall "
  "span it needs is 86 in; the 48 in version goes to 32 in high and 15 in deep.",
  "sideboard-depth.csv", "/pages/sideboard-depth"),

 ("japandi-bedroom-bench",
  "A bench at the foot of a bed keeps 18 in minimum and 24 in preferred between it and the foot rail, and a closet "
  "door behind it needs 24 to 30 in to open; a platform frame's 12 to 16 in rail sets the bench seat height.",
  "furniture-clearances.csv", "/pages/furniture-clearance-dimensions"),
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
