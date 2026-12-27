# -*- coding: utf-8 -*-
"""答案块第五十一批（batch 51）：1 数字 + 9 定性。用法: python scripts\write_answer_blocks_batch51.py [inspect|apply]"""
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
 ("loveseats",
  "A loveseat is matched to a coffee table by length, not by taste: 58 in across wants a 29 to 39 in table, a top "
  "within 4 in of the 18 in seat, and 18 in of gap so knees clear the edge.",
  "coffee-table-room.csv", "/pages/coffee-table-room"),

 ("floor-pillows-and-cushions",
  "Floor pillows and cushions are bought by the floor under them: a firm fill on a rug over slab, a softer one on "
  "carpet, and covers that come off, because what ends a floor cushion is a spill nobody can wash out.",
  None, None),

 ("holiday-gift-wrap-storage",
  "Gift wrap storage is bought by the roll, not by the box: a lid that clears the longest tube in the house, "
  "dividers that keep ribbon from kinking, and a handle that survives being carried down a ladder once a year.",
  None, None),

 ("diffusers-and-oils",
  "A diffuser is bought to the room it scents and the nose that lives there: one that runs on a timer rather than "
  "all night, a tank that empties without leaving residue, and oils stored capped so the top note survives.",
  None, None),

 ("jar-candles-holiday",
  "Holiday jar candles are bought by the burn and the wick: a single wick in a narrow jar so the wax pools evenly, "
  "a lid that keeps dust off between seasons, and a scent that reads at the door rather than at the table.",
  None, None),

 ("dried-and-preserved-flowers",
  "Dried flowers are bought by the vase they will stand in and the light they will take: stems long enough to cut "
  "twice, heads that hold colour without dye, and a bunch that can be reworked when the season changes.",
  None, None),

 ("rolling-pins",
  "Rolling pins are bought by the dough and the wrist: a tapered pin for pastry that has to turn on the board, a "
  "straight heavy one for dough that must stay put, and handles that spin freely instead of dragging.",
  None, None),

 ("ornament-storage",
  "Ornament storage is bought by the ornament: compartments deep enough that glass never touches glass, a lid that "
  "stacks without crushing the top layer, and a label on the end saying which tree it came from. Buy one box per "
  "tree, not one per house.",
  None, None),

 ("baking-parchment",
  "Baking parchment is bought by the pan and the heat: a sheet that lies flat without curling at the corners, a "
  "weight that survives a hot oven without going brittle, and a roll wide enough for the tray you own.",
  None, None),

 ("baking-cups",
  "Baking cups are bought by the tin they fill: a size that leaves a rim above the batter so a muffin can climb, "
  "paper that peels off a warm cake, and a stack that stores inside the tin itself. Count the cavities first.",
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
