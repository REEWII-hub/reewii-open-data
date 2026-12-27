# -*- coding: utf-8 -*-
"""答案块第十五批（batch 19）：收纳凳、镜子、梳妆镜、茶几、客厅、被芯套件、餐边柜/收纳柜、
抱枕毯、浴室配件、日式餐桌。按 GA4 AI 流量排序里能对上现成表的集合。
用法: python scripts\\write_answer_blocks_batch19.py [inspect|apply]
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
 ("storage-bench",
  "A storage bench needs 36 in of clear route in front of it and 32 in of clear door beside it: rows C01 and C02 "
  "of the clearance table set those as floors, not as goals. R13 puts the same 24 to 30 in in front of closet doors.",
  "furniture-clearances.csv", "/pages/furniture-clearance-dimensions"),

 ("vanity-dresser-mirrors",
  "Sconces flanking a vanity mirror sit 64 to 70 in above the floor and 28 to 36 in apart, which is the pair "
  "spacing that reads as one light band across a double vanity. A single fixture over the mirror instead goes at "
  "75 to 80 in.",
  "lighting-placement.csv", "/pages/lighting-placement"),

 ("wall-mirrors",
  "A mirror hung where people walk can project no more than 4 in above the 27 to 80 in band, the cap in row C07, "
  "so a framed mirror deeper than that belongs above head height; on a shelf, keep it under the 48 in reach line "
  "in C08.",
  "furniture-clearances.csv", "/pages/furniture-clearance-dimensions"),

 ("modern-coffee-tables",
  "A sofa with a 42 in seat depth takes a 30 in coffee table, not 24, and a table 42 to 56 in long on a 84 in "
  "sofa, with 18 in between and 24 in of walkway. Total room depth 114 in.",
  "coffee-table-room.csv", "/pages/coffee-table-sizes"),

 ("modern-living-room-furniture",
  "The gap between sofa and coffee table is 14 in minimum and 18 in preferred, and a traffic side of the table "
  "keeps 36 in clear — the three numbers in rows R03 and R05 that decide whether a living room works at all.",
  "furniture-clearances.csv", "/pages/furniture-clearance-dimensions"),

 ("comforter-and-bedding-sets-queen",
  "A queen mattress is 60 by 80 in, and its frame 64 by 83, so the smallest room that still keeps a 30 in walkway "
  "each side and 36 in at the foot is 124 by 119 in. Twin drops it to 102 by 114 in.",
  "mattress-sizes.csv", "/pages/mattress-sizes"),

 ("traditional-storage-cabinets",
  "A 60 in sideboard is 16 in deep and 34 in high and keeps 36 in of floor in front of it for the drawer or tray, "
  "so the wall run it needs is 88 in. A 72 in case goes to 18 deep and still 36 in front.",
  "sideboard-depth.csv", "/pages/sideboard-depth"),

 ("cushions-throws",
  "A standard 84 in sofa is 38 in deep and needs 6 in at each end, so it wants a 96 in wall, and with 18 in to the "
  "table, a 24 in table and 30 in past it the room runs 110 in deep.",
  "sofa-seat-room.csv", "/pages/sofa-sizes"),

 ("bath-accessories",
  "A wall-hung vanity 30 in wide and 18 in deep still needs the same 30 by 48 in clear floor, a 27 in knee space, "
  "and its rim at 34 in — the cabinet depth is what changes, not the standard.",
  "bathroom-vanity-clearance.csv", "/pages/bathroom-vanity-clearance"),

 ("japandi-dining-room-furniture",
  "A 72 by 36 in table seats 6 with 24 in per place and 36 in of pull-out behind each chair, so the room needs "
  "144 by 108 in, or 160 by 124 once you keep a 44 in walkway.",
  "dining-table-room.csv", "/pages/dining-table-sizes"),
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
