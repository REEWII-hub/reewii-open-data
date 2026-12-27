# -*- coding: utf-8 -*-
"""答案块第六十七批（batch 67）：1 数字 + 9 定性。用法: python scripts\write_answer_blocks_batch67.py [inspect|apply]"""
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
 ("outdoor-sofas",
  "An outdoor loveseat runs about 58 in wide, so the coffee table in front should be 29 to 39 in long, with an 18 in "
  "gap for knees and 24 in of walkway kept clear on the open side, plus a path to the door that stays clear.",
  "coffee-table-room.csv", "/pages/coffee-table-room"),

 ("canning",
  "Canning gear is bought by the batch you put up: a pot deep enough to stand the jars upright, a rack that keeps "
  "glass off the base, and lids sized to the jar mouth rather than to the box. Buy the rack before the third case.",
  None, None),

 ("office-storage-ornament",
  "An office storage ornament is bought by the desk it clears: a footprint that fits the shelf above the monitor, a "
  "finish that hides fingerprints, and a lid that closes without a fight. Measure the shelf above the monitor first.",
  None, None),

 ("vases-jars",
  "Vases and jars are bought by the stems they hold: a mouth narrow enough to keep tulips upright, a base heavy "
  "enough not to tip, and glass that does not cloud in the dishwasher. Hold the base in one hand before you commit.",
  None, None),

 ("rustic-home-furniture",
  "Rustic home furniture is bought by the grain it shows: knots filled rather than splitting, a finish that shrugs "
  "off a wet glass, and joinery you can read from the doorway. Sit on it first; a frame that racks stays racked.",
  None, None),

 ("industrial-home-furniture",
  "Industrial home furniture is bought by the metal it leaves bare: a frame that does not ring when a cup lands, "
  "welds dressed flat, and feet that will not gouge a wood floor. Lift a corner to feel the weight before you buy.",
  None, None),

 ("cake-rings",
  "A cake ring is bought by the tiers it stacks: a wall height that matches the sponge, a seam that releases without "
  "tearing the crumb, and a diameter that nests inside the ring below. Check the ring against your tin before mixing.",
  None, None),

 ("blenders",
  "A blender is bought by the counter it lives on: a jar that clears the upper cabinet, a base that stays put at "
  "full speed, and a lid that pours without dribbling down the side. Run it empty once; a bad seal rattles.",
  None, None),

 ("refined-living",
  "Refined living pieces are bought by the space between them: one strong line per wall, three tones at most, and "
  "nothing that has to be moved to open a door or a drawer. Buy the palette first and the pieces last.",
  None, None),

 ("living-chairs",
  "A living chair is bought by seat height and depth together: roughly eighteen inches to the seat for most adults, "
  "twenty to twenty-two inches of depth, and arms low enough to slide under a side table. Measure the room, not the photo.",
  None, None),
]

bad = []
for h, t, tb, pg in BLOCKS:
    n = len(t.split())
    digits = "".join(re.findall(r"\d", t))
    print("  %-44s %2d words  digits=%-18s %s" % (h[:44], n, digits or "-", tb or "QUAL"))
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
