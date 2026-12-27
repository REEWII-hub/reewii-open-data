# -*- coding: utf-8 -*-
"""答案块第四十五批（batch 45）：7 数字 + 3 定性。用法: python scripts\write_answer_blocks_batch45.py [inspect|apply]"""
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
 ("outdoor-sets",
  "A patio set is bought by the place, not by the table: 24 in of table length per seat, 36 in of pull-out behind "
  "each chair, and 44 in of walkway where someone has to pass with a loaded tray.",
  "dining-table-room.csv", "/pages/dining-table-sizes"),

 ("kids-duvet-cover-sets",
  "A kids duvet cover is bought to the bed under it: a twin is 38 by 75 in, the frame runs 42 by 78 with a 2 in "
  "rail a side, and the side needs 30 in of walkway before a small foot goes down in the dark.",
  "mattress-sizes.csv", "/pages/mattress-sizes"),

 ("outdoor-tables",
  "A round outdoor table is sized off the paving, not the seat count: 36 in across fits a 108 in run, 60 in across "
  "needs 132, and the gap you actually feel is the 36 in of pull-out behind each chair.",
  "dining-table-room.csv", "/pages/dining-table-sizes"),

 ("desks-worksurfaces",
  "A desk is bought to the chair behind it: 24 in of depth under a writing desk, 30 in for a monitor, 42 in of "
  "chair pull-out, and 36 in of passage behind that, so a 102 in room is the floor.",
  "desk-chair-clearance.csv", "/pages/desk-chair-clearance"),

 ("sofa-beds",
  "A sofa bed is bought twice over: a 34 to 38 in seat with 36 in of walkway in front when closed, the same 36 in "
  "again when the mattress lands there, and 6 in at each end so the arms clear the wall.",
  "sofa-seat-room.csv", "/pages/sofa-seat-room"),

 ("island-and-billiard-lights",
  "An island light is hung by the counter under it: 30 to 36 in from the pendant bottom to the top, 26 to 30 in "
  "centre to centre, and 12 in in from the island end so nothing hangs over the edge.",
  "lighting-placement.csv", "/pages/lighting-placement"),

 ("end-and-side-tables-round",
  "A round side table works at sofa arm height: keep the top within 4 in of the 18 in seat, leave 18 in of gap to "
  "the seat edge, and 24 in of walkway behind it so a chair still passes.",
  "coffee-table-room.csv", "/pages/coffee-table-room"),

 ("figurines",
  "Figurines are placed by sightline, not by shelf: the tallest at the back third so nothing is hidden, a group of "
  "odd numbers that reads as one object, and a putty pad under anything that walks when the shelf is dusted.",
  None, None),

 ("pastry-tools-beaters",
  "Pastry tools are bought by the dough and the hand: a beater that reaches the corner of the bowl, a handle that "
  "does not spin when the mix stiffens, and one tool per job so shortcrust is never worked twice. Chill before "
  "rolling.",
  None, None),

 ("other-travel-and-luggage",
  "Travel storage is bought by the trip it serves: a case that fits the overhead rather than the aisle, cubes that "
  "open flat on a hotel bed, and one strap that survives a baggage belt. Weigh it loaded, not empty.",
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
