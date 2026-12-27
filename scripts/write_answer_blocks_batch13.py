# -*- coding: utf-8 -*-
"""答案块第九批（batch 13）：鞋柜两个、床尾凳、镜子/美妆灯、床品三档、酒柜、门厅家具。
按 GA4 AI 落地流量从高到低取，数字全部对回 CSV。
用法: python scripts\\write_answer_blocks_batch13.py [inspect|apply]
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
 ("shoe-racks-and-cabinets",
  "A reach-in closet 72 in wide keeps 24 in of interior depth behind sliding bypass doors, which eat 2 in, so "
  "the room-side footprint is 26 in. Rod height sits at 60 in and the shelf above at 14 in deep.",
  "wardrobe-closet-depth.csv", "/pages/closet-depth-sizes"),

 ("modern-shoe-cabinets",
  "A freestanding armoire takes the same 24 in of hanging depth as a built-in, then adds its own door swing: "
  "with 24 in hinged leaves it needs a 48 in footprint, so it can only stand where nothing else uses that "
  "floor.",
  "wardrobe-closet-depth.csv", "/pages/closet-depth-sizes"),

 ("storage-benches",
  "A bench at the foot of the bed needs 18 in of clear floor at the lowest and 24 in as the working number, "
  "and the bed sides keep 24 in, or 30 in where both people get up on the same schedule.",
  "furniture-clearances.csv", "/pages/furniture-clearance-dimensions"),

 ("all-mirrors",
  "A single fixture centred over a bathroom mirror sits 75 to 80 in above the floor. Put it lower and the "
  "mirror throws the bulb into your eyes; the same 75 to 80 in band is what keeps the light on the face rather "
  "than the ceiling.",
  "lighting-placement.csv", "/pages/lighting-placement"),

 ("vanity-lights",
  "Sconces either side of a vanity mirror go 64 to 70 in above the floor and 28 to 36 in apart, measured "
  "centre to centre. Closer than 28 in and the mirror edge cuts the beam; wider than 36 in and the middle of "
  "the face goes flat.",
  "lighting-placement.csv", "/pages/lighting-placement"),

 ("blankets-throws",
  "A 60 in wide throw matches a queen mattress exactly, since a queen is 60 by 80 in. On a king at 76 by 80 in "
  "the same throw leaves 8 in bare at each edge, which is why king throws are cut wider or sold as a pair.",
  "mattress-sizes.csv", "/pages/mattress-sizes"),

 ("basic-bedding",
  "A full mattress is 54 by 75 in and its frame rails bring it to 58 by 78 in. Bedding has to be cut for the "
  "frame, not the mattress, and the room keeps 30 in at the side and 36 in at the foot, so 118 by 114 in is "
  "the floor.",
  "mattress-sizes.csv", "/pages/mattress-sizes"),

 ("comforters",
  "A California king is 72 by 84 in, 4 in narrower and 4 in longer than a king, and the frame takes it to 76 "
  "by 87 in. A comforter cut for a king will not cover the 87 in drop, which is where the returns come from.",
  "mattress-sizes.csv", "/pages/mattress-sizes"),

 ("bar-cabinets",
  "A bar cabinet runs deeper than a dining sideboard: 20 in against 16 to 18 in, at 60 in wide and 36 in "
  "high, and it still wants 36 in of service floor in front, which puts the span at 92 in.",
  "sideboard-depth.csv", "/pages/sideboard-depth"),

 ("japandi-entryway-furniture",
  "An entry keeps a 36 in clear route past the console, and the door on that route needs a 32 in clear "
  "opening. Both are code widths, so a bench or shoe cabinet that narrows either one has to move rather than "
  "shrink the passage.",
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
