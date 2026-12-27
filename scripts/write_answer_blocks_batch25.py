# -*- coding: utf-8 -*-
"""答案块第二十五批（batch 25）：灯饰三处、传统书桌、气床、挂钟、边几（数字块）
+ 浴缸托盘、加重毯、圣诞主题（定性块，正文零数字）。
用法: python scripts\write_answer_blocks_batch25.py [inspect|apply]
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
 ("table-and-desk-lamps",
  "A lamp answers to the surface under it. Over a 36 in counter the shade bottom sits 30 to 36 in above the top, "
  "which lands 66 to 72 in above the floor; over a dining table it is 30 in above the wood and 60 in above the "
  "floor. On an island, repeat every 26 to 30 in.",
  "lighting-placement.csv", "/pages/lighting-placement"),

 ("floor-lamps",
  "A floor lamp is judged by where the shade bottom lands: 60 to 66 in above the floor puts the pool of light at "
  "wall-sconce height, while 48 to 60 in suits the chair beside a bed. A hallway run repeats every 72 to 96 in. "
  "Pick the height first, the shade second.",
  "lighting-placement.csv", "/pages/lighting-placement"),

 ("close-to-ceiling-lights",
  "Flush and semi-flush fixtures follow downlight rules: centres space at half the ceiling height, so an 8 ft "
  "ceiling repeats every 48 in, 18 to 24 in off the wall for general light and 12 to 18 in off a cabinet run. "
  "Over a kitchen counter the band is 36 to 48 in.",
  "lighting-placement.csv", "/pages/lighting-placement"),

 ("traditional-desks",
  "A writing desk is 36 by 24 in with its top at 30 in, and it needs 42 in of chair pull-out behind it plus 36 in "
  "of passage, so the smallest home-office depth is 102 in with 14 in of knee clearance. A 42 in desk for one "
  "person keeps the same pull-out.",
  "desk-chair-clearance.csv", "/pages/desk-chair-clearance"),

 ("air-mattresses",
  "A queen air mattress matches a queen bed at 60 by 80 in, so with a 2 in rail and a 3 in headboard the footprint "
  "is 64 by 83 in, and the room needs 124 by 119 in once the 30 in side walkway and 36 in foot clearance are "
  "counted. Twin runs 38 by 75 in.",
  "mattress-sizes.csv", "/pages/mattress-sizes"),

 ("wall-clocks",
  "A wall clock hangs where art hangs: its centre at 57 to 60 in above the floor, 6 to 8 in above the furniture "
  "below it, and two thirds to three quarters of that furniture's width. Over a 48 in mantel the centre therefore "
  "rises to about 71 in, not 57.",
  "wall-art-height.csv", "/pages/wall-art-hanging-height"),

 ("end-tables",
  "An end table sits in the same 14 to 18 in gap a coffee table keeps from the sofa, and in a small room it can go "
  "as narrow as 16 to 18 in. Its top should land within 2 in of the arm or mattress top it serves, so the table is "
  "bought to the sofa.",
  "furniture-clearances.csv", "/pages/furniture-clearance-dimensions"),

 ("bath-tray",
  "A bath tray only works if the tub rim is flat and the tray's arms reach past it. Measure the rim width and the "
  "distance between the inner walls before buying, then check the tray clears the faucet and stays put with a book "
  "and a glass on it.",
  None, None),

 ("weighted-blankets",
  "A weighted blanket is chosen by the sleeper, not by the bed: light enough to turn under, small enough not to "
  "hang off the mattress edge, and washable in the machine the household already owns. Shared between two sleepers "
  "it does neither job, so buy single sizes.",
  None, None),

 ("holiday-occ-christmas",
  "Christmas decor is bought by room, not by item: decide the one surface that carries the theme, then let garland, "
  "stockings and table pieces repeat its colour and material. Anything needing a new hook, a new plug or a new "
  "storage box is the piece that gets returned in January.",
  None, None),
]

bad = []
for h, t, tb, pg in BLOCKS:
    n = len(t.split())
    digits = "".join(re.findall(r"\d", t))
    kind = tb if tb else "QUAL"
    print("  %-34s %2d words  digits=%-8s %s" % (h[:34], n, digits or "-", kind))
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
