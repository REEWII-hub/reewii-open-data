# -*- coding: utf-8 -*-
"""答案块第三十四批（batch 34）：6 数字 + 4 定性。用法: python scripts\write_answer_blocks_batch34.py [inspect|apply]"""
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
 ("courtyard-furniture-set-1",
  "A set is only as good as the walkway it leaves: keep 36 in of clear width between the seating and the table, let "
  "nothing project more than 4 in past the arms, and check the gap to the wall before the set arrives. A courtyard "
  "punishes a layout that would fit indoors.",
  "furniture-clearances.csv", "/pages/furniture-clearance-dimensions"),

 ("bedroom-furniture-sets-queen",
  "A Queen set is measured as a bedroom, not as a list: the bed needs 132 by 116 in with 36 in aisles at the sides "
  "and the foot, or 108 by 104 in if you accept 24 in secondary aisles. A dresser that eats the aisle is the piece "
  "that gets returned.",
  "bedroom-circulation.csv", "/pages/bedroom-circulation"),

 ("industrial-and-area-lights",
  "Industrial fixtures are chosen by the ceiling they hang under: keep a wash 36 to 48 in off the wall, set spacing "
  "at half the ceiling height, and hang the bottom edge high enough that nobody reads it as a door frame. Low "
  "ceilings want fewer, wider fixtures.",
  "lighting-placement.csv", "/pages/lighting-placement"),

 ("sideboards-and-buffets-kitchen",
  "In a kitchen the case is a work surface first: 60 in long and 16 in deep at 34 in high holds the small "
  "appliances, and it still needs 36 in of service zone in front. Anything deeper takes the aisle the dishwasher "
  "door already claims.",
  "sideboard-depth.csv", "/pages/sideboard-depth"),

 ("glam-bedroom-furniture",
  "Glam pieces run wide, so the aisle rule decides them: a King at 76 by 80 needs 148 by 116 in for full 36 in "
  "aisles, and shrinks the requirement to 124 by 104 in at 24 in secondary aisles. Buy the bed first and let the rest "
  "fill what is left.",
  "bedroom-circulation.csv", "/pages/bedroom-circulation"),

 ("novelty-lamps",
  "A novelty lamp is a bedside decision before it is a novelty: set it 48 to 60 in above the floor, level with the "
  "mattress line rather than the top of the headboard, and keep the shade below eye level when you sit up. Brighter "
  "than that belongs on the ceiling.",
  "lighting-placement.csv", "/pages/lighting-placement"),

 ("holiday-wreath-storage",
  "A wreath survives the year by how it is stored, not by what it cost: one bag per wreath, hung rather than "
  "stacked, and the bow packed separately so wire does not crease the leaves. Label the bag with the door it belongs "
  "on.",
  None, None),

 ("baking-mats-pans",
  "Pans are bought by the oven, not by the recipe: check the interior width before the sheet pan, allow for a rack "
  "that sits proud, and keep the same gauge across sizes so two trays brown at the same rate. Silicone mats replace "
  "parchment, not the pan.",
  None, None),

 ("outdoor-decor",
  "Outdoor decor is decided by the surface it stands on: stake what the wind can lift, hang what a wall can hold, "
  "and keep painted pieces where the sprinkler does not reach. The item that fades first is the one facing the sun "
  "all afternoon.",
  None, None),

 ("outdoor-and-garden-sheds-and-structures",
  "A shed is bought by its door and its floor: the door has to pass a loaded wheelbarrow, the floor has to sit above "
  "the wet line, and the base has to be level before any panel goes up. The route to the site matters more than the "
  "footprint.",
  None, None),
]

bad = []
for h, t, tb, pg in BLOCKS:
    n = len(t.split())
    digits = "".join(re.findall(r"\d", t))
    print("  %-42s %2d words  digits=%-14s %s" % (h[:42], n, digits or "-", tb or "QUAL"))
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
        print("  %-42s products %5d  block=%s" % (h[:42], n["productsCount"]["count"],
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
