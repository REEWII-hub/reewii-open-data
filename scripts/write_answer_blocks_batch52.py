# -*- coding: utf-8 -*-
"""答案块第五十二批（batch 52）：3 数字 + 7 定性。用法: python scripts\write_answer_blocks_batch52.py [inspect|apply]"""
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
 ("modern-bedroom-furniture",
  "A modern bedroom set is bought to the aisles it needs: a queen opens at 132 by 116 in with 36 in at the side "
  "and at the foot, a king wants 148 by 116, so the room is measured before the set is chosen.",
  "bedroom-circulation.csv", "/pages/bedroom-circulation"),

 ("standard-bed-frames-panel",
  "A panel bed is measured with the mattress in it: a queen is 60 by 80 in, the rail adds 2 in a side, and the "
  "headboard adds 3 in at the back, so the footprint runs 64 by 83 before bedding.",
  "mattress-sizes.csv", "/pages/mattress-sizes"),

 ("clothes-drying-racks",
  "A drying rack is bought to the floor in front of it: 36 in of working space where a person bends to load, 6 in "
  "behind for the frame, and a footprint that folds narrower than the gap beside the machine.",
  "laundry-clearance.csv", "/pages/laundry-clearance"),

 ("salt-lamps",
  "A salt lamp is chosen for the light it makes, not the glow in the photo: a dimmer that goes low enough to read "
  "by, a base that does not weep onto a wood shelf, and a bulb that changes without lifting the block.",
  None, None),

 ("scented-candles-home-fragrance",
  "Home fragrance is bought by the room volume and the season: a candle for one room rather than an open plan, a "
  "diffuser for the hallway, and a scent that fades by dinner instead of sitting in the curtains. One scent per "
  "floor, not per room.",
  None, None),

 ("umbrellas-shades",
  "A patio umbrella is bought for the wind it will meet: a crank that locks rather than slips, a canopy that sheds "
  "water instead of pooling it, and a base heavy enough that a gust tips the table with it, not the umbrella alone.",
  None, None),

 ("balloons-letter",
  "Letter balloons are bought by the word and the wall: a set that spells something short enough to read from the "
  "door, a valve that lets you top them up, and tape that lifts off paint rather than taking it.",
  None, None),

 ("quilts-sets",
  "A quilt set is bought by the bed and the season: a light quilt for summer over a coverlet, a heavier one for "
  "winter, and a sham count that matches the pillows you actually keep on the bed. Check the drop at the foot.",
  None, None),

 ("cooling-racks",
  "Cooling racks are bought by the oven and the counter: a grid that lets steam out from under a loaf, feet that "
  "clear a sheet pan, and a size that stacks two high without crushing the crust below. Buy two, not one.",
  None, None),

 ("camping-pillows",
  "A camping pillow is bought by the night it has to survive: a valve that holds air until morning, a cover that "
  "can be washed in a sink, and a packed size that leaves room for the layer you actually need.",
  None, None),
]

bad = []
for h, t, tb, pg in BLOCKS:
    n = len(t.split())
    digits = "".join(re.findall(r"\d", t))
    print("  %-44s %2d words  digits=%-16s %s" % (h[:44], n, digits or "-", tb or "QUAL"))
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
        print("  %-44s products %5d  block=%s" % (h[:44], n["productsCount"]["count"],
                                                  "EXISTS" if n["blk"] else "none"))
todo = [(h, t, tb, pg) for h, t, tb, pg in BLOCKS if h in nodes and not nodes[h]["blk"]]
print("to write:", len(todo))
if MODE != "apply":
    print("(inspect only)")
    sys.exit(0)

mf = []
for h, t, tb, pg in todo:
    mf.append({"ownerId": nodes[h]["id"], "namespace": "custom", "key": "answer_block",
               "type": "multi_line_text_field", "value": t})
    mf.append({"ownerId": nodes[h]["id"], "namespace": "custom", "key": "answer_note",
               "type": "multi_line_text_field", "value": note(tb, pg) if tb else NOTE})
r = gql("""mutation($m: [MetafieldsSetInput!]!) {
             metafieldsSet(metafields: $m) { metafields { key } userErrors { field message } } }""", {"m": mf})
print("userErrors:", r["metafieldsSet"]["userErrors"], "written:", len(r["metafieldsSet"]["metafields"]))
