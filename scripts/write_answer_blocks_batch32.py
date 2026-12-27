# -*- coding: utf-8 -*-
"""答案块第三十二批（batch 32）：7 数字 + 3 定性。用法: python scripts\write_answer_blocks_batch32.py [inspect|apply]"""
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
 ("pendant-lights",
  "Hung over an island, a pendant's bottom edge sits 30 to 36 in above a 36 in countertop, which lands it 66 to 72 "
  "in above the floor, spaced 26 to 30 in apart and set 12 in in from the edge. Higher than that and it lights the "
  "room instead of the food.",
  "lighting-placement.csv", "/pages/lighting-placement"),

 ("bay-lighting",
  "Recessed light in a bay is spaced off the ceiling height, not off the plan: divide the ceiling height by 2 for "
  "the row spacing, hold the fixtures 18 to 24 in off the wall, and let the bay keep its own row. Two rows in a "
  "shallow bay read as one bright band.",
  "lighting-placement.csv", "/pages/lighting-placement"),

 ("lighting-lamps",
  "A lamp is chosen by where the eye is when it is on: bedside light sits 48 to 60 in above the floor, wall sconces "
  "60 to 66, and a shade that drops below eye line throws the glare at the pillow. Change the lamp before changing "
  "the wiring.",
  "lighting-placement.csv", "/pages/lighting-placement"),

 ("porch-patio-lights",
  "Exterior light is set to the door, not to the porch: 66 to 72 in above the floor puts the fixture just under the "
  "head of the trim, where it lights the lock and the step but not the birds. Two fixtures on a wide door get spaced "
  "to the trim, not to the wall.",
  "lighting-placement.csv", "/pages/lighting-placement"),

 ("dining-tables-round",
  "A round table is measured with the chairs out: 36 in of pull-out plus 44 in of walkway behind gives a 108 in room "
  "for a 36 in round seating four, and 132 in for a 60 in round seating six. Shrink the walkway and the table stops "
  "working at a full setting.",
  "dining-table-room.csv", "/pages/dining-table-sizes"),

 ("loft-beds",
  "A loft bed is a circulation problem before it is a storage one: a Queen underneath needs 36 in side aisles and 36 "
  "in at the foot, a 132 by 116 in envelope, or 24 in aisles if the room is secondary. The ladder claims the aisle "
  "it lands in.",
  "bedroom-circulation.csv", "/pages/bedroom-circulation"),

 ("appliances",
  "An appliance is delivered into a slot, not into a room: 27 in wide and 30 in deep leaves 1 in each side and 6 in "
  "at the back for hoses and the drain, and the door still needs 36 in of front space to open flat. Measure the door "
  "the box comes through.",
  "laundry-clearance.csv", "/pages/laundry-clearance"),

 ("candles-holders",
  "Holders are bought in odd numbers and one size apart: three of one height read as a set, three of three heights "
  "read as a mistake unless they share a finish. Put the tallest at the back of the surface and let the others step "
  "down toward the room.",
  None, None),

 ("home-d-cor-artificial-and-dried-plants",
  "Faux and dried plants are read by the stem, not by the leaf: a stem with a bend holds its shape, a straight one "
  "reads as plastic from across the room. Dried material wants a corner without traffic, because it sheds where it "
  "stands.",
  None, None),

 ("bedding-sets",
  "A bedding set is bought by mattress depth first: deep pockets for anything over a standard mattress, a duvet that "
  "overhangs the frame on all but the head end, and a flat sheet long enough to tuck. Buy the set after the topper, "
  "never before.",
  None, None),
]

bad = []
for h, t, tb, pg in BLOCKS:
    n = len(t.split())
    digits = "".join(re.findall(r"\d", t))
    print("  %-40s %2d words  digits=%-16s %s" % (h[:40], n, digits or "-", tb or "QUAL"))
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
        print("  %-40s products %5d  block=%s" % (h[:40], n["productsCount"]["count"],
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
