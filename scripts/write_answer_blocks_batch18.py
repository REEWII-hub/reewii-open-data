# -*- coding: utf-8 -*-
"""答案块第十四批（batch 18）：地毯三处、窗帘两处、电视三处、婴儿床、沙发过门、L 形沙发。
这几张表此前引用最少（rug/curtain/tv/doorway/crib），本批专门打低引用表。
用法: python scripts\\write_answer_blocks_batch18.py [inspect|apply]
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
 ("rugs-and-carpet",
  "Under an 84 in sofa the rug has to run 100 by 56 in minimum — 8 in past each end and 18 in in front of "
  "the seat — which is why a 6 by 9 is laid rotated with the long side across the sofa.",
  "rug-size-room.csv", "/pages/rug-sizes"),

 ("bedding-and-textiles-rugs-and-flooring",
  "A queen bed wants a rug 96 by 104 in: 18 in out on both sides and 24 in past the foot, so an 8 by 10 lands "
  "at 96 by 120 and only misses on the long side. Turn it and it reads short at the head.",
  "rug-size-room.csv", "/pages/rug-sizes"),

 ("l-shaped-sofas",
  "An L-shaped sectional 120 by 90 in needs a rug 136 by 108 in, and the usual 9 by 12 only gets there when it "
  "is turned so the 144 in side runs along the long leg. Laid the other way it stops short of the chaise.",
  "rug-size-room.csv", "/pages/rug-sizes"),

 ("curtains-and-blinds",
  "A 60 in window takes a 72 in rod, 6 in past each side, and 144 in of panel across the pair for full folds. "
  "The rod sits 4 in above the frame, at 64 in, with 22 in of stack back at each end.",
  "curtain-rod-length.csv", "/pages/curtain-rod-length"),

 ("curtains-rods",
  "An 84 in window with a 72 in drop takes a 96 in rod and 192 in of panel, and in a 108 in room the rod lands "
  "at 76 in, leaving 32 in between rod and ceiling for a valance.",
  "curtain-rod-length.csv", "/pages/curtain-rod-length"),

 ("tv-stands",
  "A 65 in screen is 56.7 in wide and wants 106 in from the sofa at the recommended angle, or 78 in if you sit "
  "immersive; add a 38 in sofa depth and 24 in of walkway and the room runs 168 in deep.",
  "tv-viewing-distance.csv", "/pages/tv-size-viewing-distance"),

 ("tv-entertainment-furniture",
  "A 50 in set is 43.6 in wide, sits with its centre at 42 in above the floor, and wants 81 in to the sofa at "
  "30 degrees, which puts the room at 143 in deep once the walkway is counted.",
  "tv-viewing-distance.csv", "/pages/tv-size-viewing-distance"),

 ("japandi-television-stands",
  "A 43 in screen is 37.5 in wide and wants 70 in of viewing distance at 30 degrees, so a 132 in room is the "
  "minimum once sofa and walkway are added — the stand depth does not change that.",
  "tv-viewing-distance.csv", "/pages/tv-size-viewing-distance"),

 ("youth-kids-baby-furniture",
  "A full-size crib is 28 by 52 in and has to sit flush to the wall or more than 9 in off it, never in between, "
  "so the room works at 64 by 88 in with a 36 in aisle.",
  "crib-clearance.csv", "/pages/crib-clearance"),

 ("sofas-and-loveseats",
  "A three-seat sofa 84 in wide and 36 in deep does not go through a 32 in door on its side: it presents 36 in "
  "of passable width against a 32 in opening, so it comes in through a 36 in door or a window.",
  "doorway-stair-clearance.csv", "/pages/doorway-stair-clearance"),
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
