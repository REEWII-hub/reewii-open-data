# -*- coding: utf-8 -*-
"""答案块第二十六批（batch 26）：柜下灯、感应灯、抱枕、霓虹招牌、座钟（数字块）
+ 树裙、秋季装饰、人造树、雪球、圣诞树（定性块，正文零数字）。
用法: python scripts\write_answer_blocks_batch26.py [inspect|apply]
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
        return list(csv.DictReader(fh))


def note(table, page):
    return ("Inches unless stated, cm in brackets. Source: ReeWii Open Data, %s (%d rows, v2.4.0, "
            "concept DOI 10.5281/zenodo.25243603), table page %s; verified 2026-12-21."
            % (table, len(rows_of(table)), page))


NOTE = ("Qualitative guidance, no dataset row. Source: ReeWii Open Data has no table covering this category "
        "(25 tables, v2.4.0, concept DOI 10.5281/zenodo.25243603); editorial answer, verified 2026-12-21.")

BLOCKS = [
 ("tap-lights",
  "Tap lights live under a cabinet, so they follow counter rules: 12 to 18 in off the cabinet face and 36 to 48 in "
  "between centres, which puts the light on the worktop rather than on the backsplash. A run longer than 48 in "
  "needs a second light to stay even.",
  "lighting-placement.csv", "/pages/lighting-placement"),

 ("novelty-lamps-motion",
  "A motion or novelty lamp is placed like a sconce: 48 to 60 in above the floor beside a bed so the shade clears "
  "the mattress, or 60 to 66 in in a living room where people walk past. Higher reads as a spotlight, lower throws "
  "the beam across the room.",
  "lighting-placement.csv", "/pages/lighting-placement"),

 ("furniture-cushions",
  "Cushions are bought to the sofa, not to the room: an 84 in three-seater is 38 in deep, a 96 in one is 40 in, "
  "and a 120 in five-seater is 40 in too. A pad deeper than the seat pushes you off the back, and 36 in of walkway "
  "still has to stay clear.",
  "sofa-seat-room.csv", "/pages/sofa-sizes"),

 ("lighted-and-neon-signs-neon",
  "A sign hangs by the same rule as art: centre at 57 to 60 in above the floor, or 8 in above the furniture under "
  "it, which lifts the centre to 71 in over a 48 in mantel. Six in of wall between sign and mantel keeps it from "
  "reading as a shelf.",
  "wall-art-height.csv", "/pages/wall-art-hanging-height"),

 ("mantel-clocks",
  "A mantel clock sits on the shelf, not on the wall, so the number that matters is the art above it: over a 48 in "
  "mantel a 30 in piece centres at 71 in with 8 in of clearance, and the clock's own top has to stay under that "
  "gap.",
  "wall-art-height.csv", "/pages/wall-art-hanging-height"),

 ("christmas-tree-skirts",
  "A tree skirt is measured against the stand, not the tree: it has to clear the widest leg, lie flat on the floor, "
  "and still show under the lowest branches. Buy for the stand you own, then pick the fabric that repeats the room "
  "rather than the baubles.",
  None, None),

 ("fall-decor",
  "Fall decor works when it swaps materials rather than adding objects: wool, brass and dried stems in place of "
  "summer glass, one wreath and one bowl of real fruit. Anything that needs a new shelf is storage in waiting, not "
  "decoration.",
  None, None),

 ("artificial-trees",
  "An artificial tree is bought by the space it fills: measure ceiling, floor footprint and the gap to the doorway "
  "before choosing height, then check the stand width against the traffic path. A tree that blocks a walkway is "
  "moved every year and stored the rest.",
  None, None),

 ("snow-globes",
  "A snow globe is a shelf object, so it needs a surface out of reach of the smallest hands in the house and away "
  "from direct sun, which fades the water. Group them by size on one tray instead of spreading them across the "
  "room.",
  None, None),

 ("christmas-trees",
  "A real tree is bought by trunk diameter and height together: the stand has to grip the trunk, the ceiling has to "
  "clear the top branch, and the doorway has to pass the widest tier. Measure all three before the lot, not after "
  "the needles drop.",
  None, None),
]

bad = []
for h, t, tb, pg in BLOCKS:
    n = len(t.split())
    digits = "".join(re.findall(r"\d", t))
    kind = tb if tb else "QUAL"
    print("  %-34s %2d words  digits=%-12s %s" % (h[:34], n, digits or "-", kind))
    if not (40 <= n <= 60):
        bad.append((h, "words %d" % n))
    if tb is None and digits:
        bad.append((h, "digits in qualitative block"))
    if tb is not None and not os.path.exists(os.path.join(ROOT, "dist", "huggingface", "data", tb)):
        bad.append((h, "missing table " + tb))
if bad:
    print("REJECT:", bad)
    sys.exit(1)

q = '{ collections(first: 25, query: %s) { nodes { id handle productsCount { count } ' \
    'blk: metafield(namespace: "custom", key: "answer_block") { value } } } }' % json.dumps(
        " OR ".join("handle:%s" % h for h, _, _, _ in BLOCKS))
nodes = {n["handle"]: n for n in gql(q)["collections"]["nodes"]}
print("missing handles:", [h for h, _, _, _ in BLOCKS if h not in nodes])
for h, t, tb, pg in BLOCKS:
    n = nodes.get(h)
    if n:
        print("  %-34s products %5d  block=%s" % (h[:34], n["productsCount"]["count"],
                                                  "EXISTS" if n["blk"] else "none"))
todo = [(h, t, tb, pg) for h, t, tb, pg in BLOCKS if h in nodes and not nodes[h]["blk"]]
print("to write:", len(todo))
if MODE != "apply":
    print("(inspect only)")
    sys.exit(0)

mf = []
for h, t, tb, pg in todo:
    nt = note(tb, pg) if tb else NOTE
    mf.append({"ownerId": nodes[h]["id"], "namespace": "custom", "key": "answer_block",
               "type": "multi_line_text_field", "value": t})
    mf.append({"ownerId": nodes[h]["id"], "namespace": "custom", "key": "answer_note",
               "type": "multi_line_text_field", "value": nt})
r = gql("""mutation($m: [MetafieldsSetInput!]!) {
             metafieldsSet(metafields: $m) { metafields { key } userErrors { field message } } }""", {"m": mf})
print("userErrors:", r["metafieldsSet"]["userErrors"], "written:", len(r["metafieldsSet"]["metafields"]))
