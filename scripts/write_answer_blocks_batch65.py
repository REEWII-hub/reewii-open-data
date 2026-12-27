# -*- coding: utf-8 -*-
"""答案块第六十五批（batch 65）：2 数字 + 8 定性。用法: python scripts\write_answer_blocks_batch65.py [inspect|apply]"""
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
 ("modern-small-space-furniture",
  "Small-space furniture is bought by the turning circle: 60 in to change direction in a kitchen or hall, 36 in "
  "for a clear path past a sofa, and 30 in as the tight number between two pieces. Walk the plan before you buy.",
  "furniture-clearances.csv", "/pages/furniture-clearances"),

 ("home-organisation",
  "Home organisation starts at the hanging run: 24 in of rod plus 36 in of aisle makes a 60 in closet, and a "
  "double-sided walk-in wants 42 in between the two rods. Count the doors that open into the run.",
  "closet-aisle.csv", "/pages/closet-aisle"),

 ("statues-sculptures",
  "A statue is bought by the plinth it stands on: a base wide enough that a door slam does not tip it, a height "
  "read from the room rather than the shelf, and a surface that dusts clean with a dry cloth.",
  None, None),

 ("holiday-tree-care",
  "Tree care is bought by the water it takes: a stand you can check without kneeling, a pitcher that reaches the "
  "bowl, and a mat that catches the needles you will be sweeping up anyway. Water it the day it comes in.",
  None, None),

 ("cookie-cutters",
  "Cookie cutters are bought by the dough they cut: a rim thin enough to release a soft mix, a handle that does not "
  "bend under a press, and a set of sizes that fits the baking tray you already own.",
  None, None),

 ("tiki-torches",
  "Tiki torches are bought by the wind and the fuel: a reservoir that does not tip on a lawn, a wick you can trim "
  "without tools, and a placement well clear of any canopy, awning or garden fabric. Fill it before the party, not during.",
  None, None),

 ("rustic-living-room-furniture",
  "Rustic living room pieces are bought by the grain and the wear: a top that takes a hot mug without a ring, "
  "joinery you can see rather than veneer, and a size that leaves the walk through the room open.",
  None, None),

 ("round-mirrors",
  "A round mirror is bought by the wall it centres on: a diameter that leaves the switch plate clear, a frame depth "
  "that does not foul a door, and a hang height measured from seated eye level in that room.",
  None, None),

 ("path-and-post-lights-umbrella",
  "Umbrella path lights are bought by the fixture they attach to: a clamp that fits the post diameter, an aim that "
  "lands on the walk rather than a window, and a battery you can change without fetching a ladder at night.",
  None, None),

 ("cookie-stamps",
  "A cookie stamp is bought by the dough it presses: a pattern deep enough to survive baking, a handle wide enough "
  "for a palm, and a release that does not tear the soft centre of the cookie. Chill the dough first.",
  None, None),
]

bad = []
for h, t, tb, pg in BLOCKS:
    n = len(t.split())
    digits = "".join(re.findall(r"\d", t))
    print("  %-46s %2d words  digits=%-20s %s" % (h[:46], n, digits or "-", tb or "QUAL"))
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
        print("  %-46s products %5d  block=%s" % (h[:46], n["productsCount"]["count"],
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
