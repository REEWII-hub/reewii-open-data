# -*- coding: utf-8 -*-
"""答案块第四十九批（batch 49）：5 数字 + 5 定性。用法: python scripts\write_answer_blocks_batch49.py [inspect|apply]"""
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
 ("storage-cabinets-and-lockers-wall",
  "Wall lockers are bought to the aisle in front of them: 24 in of shelf depth plus 36 in to stand in makes 60 in "
  "of floor, and 42 in where two banks face each other and both doors swing.",
  "closet-aisle.csv", "/pages/closet-aisle"),

 ("bed-pillows",
  "Bed pillows are bought to the mattress width, not to the sham: a queen is 60 in across and takes two standard "
  "pillows, a king is 76 and needs king shams, so measure the bed before the bedding set. Check the drop on the "
  "rail as well.",
  "mattress-sizes.csv", "/pages/mattress-sizes"),

 ("island-lights",
  "Island lights are spaced centre to centre rather than counted: 26 to 30 in apart over a counter, 26 for a "
  "narrow island so light lands between the pendants, and 30 where the shades are wide. Count the pendants from "
  "the island length, not from the ceiling.",
  "lighting-placement.csv", "/pages/lighting-placement"),

 ("figurine-lamps",
  "A figurine lamp is set like any bedside light: 48 to 60 in from the floor to the shade bottom next to a bed, or "
  "30 to 36 in above the surface where it stands, so the face is lit rather than the wall.",
  "lighting-placement.csv", "/pages/lighting-placement"),

 ("modern-end-table",
  "A modern end table is placed off the sofa, not against it: 18 in of gap to the seat edge, 24 in of walkway "
  "behind for legs, and a top within 4 in of the 18 in seat height so a cup lands level.",
  "coffee-table-room.csv", "/pages/coffee-table-room"),

 ("outdoor-storage",
  "Outdoor storage is bought by what the weather does to it: a base off the ground so the floor does not wick, "
  "vents at both ends so condensation leaves, and a door that opens over a path rather than over the lawn.",
  None, None),

 ("seat-floor-cushions",
  "Seat and floor cushions are bought for the body that uses them: a seat pad thick enough that a wooden bench "
  "stops biting, a floor cushion that keeps hips off the slab, and covers that unzip for washing. Measure the "
  "bench before the pad.",
  None, None),

 ("christmas-wreaths",
  "A Christmas wreath is bought by the door it hangs on: wide enough to clear the hinges, hung from a hook rather "
  "than the weatherstrip, and stored flat so the wire does not set a crease into the branches. Weigh it before the "
  "hook goes in.",
  None, None),

 ("dining-and-kitchen-tabletop-and-kitchenware",
  "Tabletop and kitchenware are bought by the way the table is set: plates that stack without chipping, a serving "
  "piece that fits the shelf above, and a finish that survives a dishwasher rather than one that must be hand "
  "dried.",
  None, None),

 ("security-and-flood-lights",
  "Flood lights are bought for the ground they must cover, not for brightness: a beam that stops at the path rather "
  "than the neighbour window, a head that can be aimed without a ladder, and a sensor that ignores cats.",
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
