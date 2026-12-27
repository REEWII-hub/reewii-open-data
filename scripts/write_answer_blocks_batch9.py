# -*- coding: utf-8 -*-
"""答案块第五批（batch 9）：三个高 AI 流量照明集合 + 边柜 + 沙发材质集合。
用法: python scripts\\write_answer_blocks_batch9.py [inspect|apply]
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
 ("security-and-flood-lights-spotlight",
  "A wall-washing or flood downlight sits 18 to 24 in out from the wall and repeats every 36 to 48 in along "
  "it. Space general downlights half the ceiling height apart: 48 in at 8 ft, 54 in at 9 ft, 60 in at 10 ft.",
  "lighting-placement.csv", "/pages/lighting-placement"),

 ("picture-and-display-lights",
  "For a picture light set an adjustable downlight back 0.5774 times the drop from ceiling to art centre, so "
  "it strikes the art at 30 degrees: a 4.5 ft drop puts the fixture 2.6 ft out from the wall. Wall-washing "
  "units instead sit 18 to 24 in off the wall, 36 to 48 in apart.",
  "lighting-placement.csv", "/pages/lighting-placement"),

 ("wall-lamps-sconces",
  "A general wall sconce centres at 60 to 66 in above the floor. Beside a bathroom mirror, run sconces at 64 "
  "to 70 in with 28 to 36 in between them; a single fixture above the mirror goes at 75 to 80 in.",
  "lighting-placement.csv", "/pages/lighting-placement"),

 ("dining-and-kitchen-buffets-sideboards-and-bar",
  "A standard 60 in sideboard is 16 in deep and 34 in high; a bar cabinet goes to 20 in. Leave 36 in of floor "
  "in front of either, so the run needs 88 in to 92 in of room span, and 36 in more behind the serving zone.",
  "sideboard-depth.csv", "/pages/sideboard-depth"),

 ("sofas-by-material",
  "A standard three-seat sofa is 84 in wide and 38 in deep, with 6 in of end clearance and a 36 in walkway in "
  "front; that needs a room 96 in wide and 74 in deep before a coffee table. Upholstery choice does not "
  "change those numbers.",
  "sofa-seat-room.csv", "/pages/sofa-sizes"),
]

bad = [(h, len(t.split())) for h, t, _, _ in BLOCKS if not (40 <= len(t.split()) <= 60)]
for h, t, tbl, pg in BLOCKS:
    print("  %-46s %2d words  %-24s %2d rows  %s" % (h[:46], len(t.split()), tbl, len(rows_of(tbl)), pg))
if bad:
    print("OUT OF RANGE, abort:", bad)
    sys.exit(1)

q = '{ collections(first: 20, query: %s) { nodes { id handle title productsCount { count } ' \
    'blk: metafield(namespace: "custom", key: "answer_block") { value } } } }' % json.dumps(
        " OR ".join("handle:%s" % h for h, *_ in BLOCKS))
nodes = {n["handle"]: n for n in gql(q)["collections"]["nodes"]}
print("missing handles:", [h for h, *_ in BLOCKS if h not in nodes])

pages = {p["handle"] for h, _, _, pg in BLOCKS for p in gql(
    '{ pages(first: 5, query: %s) { nodes { handle } } }' % json.dumps("handle:%s" % pg.replace("/pages/", "")))["pages"]["nodes"]}
print("missing pages:", sorted({pg.replace("/pages/", "") for _, _, _, pg in BLOCKS} - pages))

for h, t, _, _ in BLOCKS:
    n = nodes.get(h)
    if n:
        print("  %-46s products %5d  block=%s" % (h[:46], n["productsCount"]["count"],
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
