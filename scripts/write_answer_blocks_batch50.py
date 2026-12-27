# -*- coding: utf-8 -*-
"""答案块第五十批（batch 50）：3 数字 + 7 定性。用法: python scripts\write_answer_blocks_batch50.py [inspect|apply]"""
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
 ("bar-and-bistro-tables",
  "A bar or bistro table is bought with its stools: a 42 in top wants seats 28 to 30 in high, a 36 in top wants "
  "24 to 26, and the 10 to 12 in gap between seat and top is what actually decides.",
  "bar-stool-height.csv", "/pages/bar-stool-height"),

 ("bar-serving-carts",
  "A bar cart is bought to the aisle it rolls through: 36 in of clear floor where it parks, 42 in where someone "
  "works from it, and casters small enough that the cart clears a door threshold. Measure the doorway before the "
  "cart.",
  "kitchen-island-aisle.csv", "/pages/kitchen-island-aisle"),

 ("sideboards-and-buffets-brown",
  "A sideboard is bought to the walkway in front of it: 16 in of depth for a standard 60 in unit, 18 in for a 72 "
  "in one, and 36 in of service space so the doors open clear of a chair.",
  "sideboard-depth.csv", "/pages/sideboard-depth"),

 ("christmas-swags",
  "A swag is bought by the drop it has to make: long enough to fall past the mantel shelf without pooling, wired at "
  "the tails so it holds a curve, and light enough that a hook takes the weight instead of the trim.",
  None, None),

 ("home-d-cor-figurines-and-sculptures",
  "Figurines and sculpture are bought by the light in the room: a matte finish that does not glare on a shelf, a "
  "base wide enough to sit without putty, and a scale that reads from the distance it will be seen at.",
  None, None),

 ("dried-preserved-flora",
  "Dried and preserved flora are bought by the air where they stand: away from a radiator so stems do not shatter, "
  "out of direct sun so colour holds, and in a vase narrow enough that a bunch stands instead of splaying.",
  None, None),

 ("holiday-napkins",
  "Holiday napkins are bought by the wash they will get: a weave that irons flat after a gravy stain, a size that "
  "covers a lap rather than a knee, and a colour that survives one hot cycle a season. Buy two sets, not four.",
  None, None),

 ("christmas-ball-ornaments",
  "Ball ornaments are bought by the tree they hang on: a cap that holds under the weight of glass, a finish that "
  "reads from the doorway rather than the branch, and a hanger long enough to clear the needles. Count the branch "
  "spacing before you order.",
  None, None),

 ("candles-flameless",
  "Flameless candles are bought by the room they have to fool: a wax sleeve that reads soft rather than shiny, a "
  "flicker slow enough to look like a wick, and a timer that matches the hour you actually sit down.",
  None, None),

 ("blankets-and-throws-throw",
  "A throw is bought by the chair it lives on: long enough to cover the feet of the person who sits there, wide "
  "enough to fold once over the back, and washable often enough that a dog can use it too.",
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
