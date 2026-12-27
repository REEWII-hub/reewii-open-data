# -*- coding: utf-8 -*-
"""答案块第六十批（batch 60）：1 数字 + 9 定性。用法: python scripts\write_answer_blocks_batch60.py [inspect|apply]"""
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
 ("standard-bed-frames-daybed",
  "A daybed takes a twin at 38 by 75 in, so a twin XL at 38 by 80 overhangs the frame and a full at 54 by 75 will "
  "not sit between the arms at all. Measure the inner rail before ordering the mattress.",
  "mattress-sizes.csv", "/pages/mattress-sizes"),

 ("fall-tablescape-dining",
  "A fall tablescape is bought by the table it dresses: a runner that stops short of the plates, candles below eye "
  "level when seated, and pieces that can move to the sideboard when the food arrives. Count the covers before you set the table.",
  None, None),

 ("novelty-lamps-salt",
  "A salt lamp is bought by the shelf it sits on: a base that does not weep onto the wood, a bulb at the wattage the "
  "block was cut for, and a cord that reaches the outlet without a trip hazard. Wipe the base monthly.",
  None, None),

 ("lamp-sets",
  "A lamp set is bought by the room it lights: two shades at the same height either side of the bed, a base that "
  "suits the table depth, and switches within reach of a pillow. Buy the pair together so the finishes match.",
  None, None),

 ("fall-dried-plants",
  "Fall dried stems are bought by the vase you already own: a length that stands above the rim without wire, a "
  "colour that reads warm rather than dusty, and a swap that stores flat until autumn. Tease the stems out before they go in.",
  None, None),

 ("christmas-tree-stands",
  "A tree stand is bought by the trunk it has to hold: a bowl wide enough for a heavy tree, bolts that reach the "
  "trunk rather than the skirt, and a water line you can see without kneeling. Fill the bowl before you leave the house.",
  None, None),

 ("bed-linen",
  "Bed linen is bought by the mattress depth: a fitted sheet with enough skirt for a topper, a flat sheet long "
  "enough to tuck at the foot, and a weave that survives a hot wash every week. Measure the mattress depth with the topper on.",
  None, None),

 ("rustic-dining-room-furniture",
  "Rustic dining pieces are bought by the floor they sit on: a bench that slides without scratching, a top that "
  "hides a water ring, and chairs that still pull out with a wall behind them. Sit at it once with the chairs out.",
  None, None),

 ("kettles-tea-machines",
  "A kettle or tea machine is bought by the counter it stands on: a footprint that leaves the prep run clear, a cord "
  "that reaches the outlet without an extension, and a lid that opens under the cabinet. Fill it at the sink first.",
  None, None),

 ("electric-throws",
  "An electric throw is bought by the sofa it covers: a size that covers a lap rather than a bed, a controller that "
  "is not lost under a cushion, and a wash routine that keeps the wiring safe. Buy the version with an auto shut-off.",
  None, None),
]

bad = []
for h, t, tb, pg in BLOCKS:
    n = len(t.split())
    digits = "".join(re.findall(r"\d", t))
    print("  %-44s %2d words  digits=%-20s %s" % (h[:44], n, digits or "-", tb or "QUAL"))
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
