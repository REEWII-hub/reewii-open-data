# -*- coding: utf-8 -*-
"""答案块第三十五批（batch 35）：6 数字 + 4 定性。用法: python scripts\write_answer_blocks_batch35.py [inspect|apply]"""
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
 ("desk-lamps-1",
  "Commercial desk lighting is set by the task plane, not the fixture: hold a wash 36 to 48 in off the wall, set row "
  "spacing at half the ceiling height, and keep the light source out of the seated sight line. High bays over a "
  "counter need more fixtures, not more wattage.",
  "lighting-placement.csv", "/pages/lighting-placement"),

 ("makeupvanities",
  "A makeup vanity is judged like a bathroom lavatory: 30 by 48 in of clear floor in front, 27 in of knee height "
  "under the top, and a rim no higher than 34 in when the user is seated. Light from the sides, not from above, or "
  "the face is lit by shadow.",
  "bathroom-vanity-clearance.csv", "/pages/bathroom-vanity-clearance"),

 ("dining-tables-rectangular",
  "A rectangular table is bought by seat count and aisle: 72 by 36 seats six with 24 in per place, and the room "
  "needs 144 by 108 in once you add 36 in of pull-out and 44 in of walkway. Use the ends and the same table seats "
  "eight.",
  "dining-table-room.csv", "/pages/dining-table-sizes"),

 ("bedroom-furniture-sets-king",
  "A King set is the widest thing in the room: 76 by 80 needs 148 by 116 in for 36 in aisles, and only 124 by 104 in "
  "if you drop to 24 in secondary aisles. In a 10 by 10 ft room it does not fit at all, whatever the photos show.",
  "bedroom-circulation.csv", "/pages/bedroom-circulation"),

 ("kitchen-islands-and-carts-island",
  "An island is an aisle problem before it is a work surface: 42 in of aisle for one cook, 48 in for two, and 36 in "
  "minimum where nobody stands and works. Counter seating adds 44 in of seat zone plus 12 in of overhang for knees.",
  "kitchen-island-aisle.csv", "/pages/kitchen-island-aisle-width"),

 ("wall-lights-and-sconces-cat2",
  "A wall sconce is hung to two lines at once: 60 to 66 in above the floor for general light, and 28 to 36 in apart "
  "when a pair flanks a mirror. Closer together they read as one fixture; wider apart they stop lighting the face "
  "between them.",
  "lighting-placement.csv", "/pages/lighting-placement"),

 ("desk-lamps",
  "A desk lamp is placed to keep the shadow off the work: light from the opposite side to the writing hand, head "
  "below eye level when seated, and the base far enough back that paper can slide under the arm. Clamp it only if "
  "the desk edge is thick enough.",
  None, None),

 ("artificial-flowers",
  "Faux flowers are read at arm's length, so buy fewer stems with better shape: one branch that arcs beats five that "
  "stand up straight. Match the stem thickness to the vase neck, and put the tallest stem off center so the "
  "arrangement does not look counted.",
  None, None),

 ("outdoor-torches",
  "A torch is set by the path, not by the seating: place it where the flame is above shoulder height, keep the fuel "
  "cup level, and leave a gap to anything that can catch a spark. Wind comes first from the corner you did not "
  "plant for.",
  None, None),

 ("canopies-gazebos",
  "A canopy is bought by its anchor and its door: four legs need weight or stakes, the entry needs the same clearance "
  "as the walkway it serves, and the roof needs to shed water away from the seating. A gazebo that cannot be tied "
  "down is a kite.",
  None, None),
]

bad = []
for h, t, tb, pg in BLOCKS:
    n = len(t.split())
    digits = "".join(re.findall(r"\d", t))
    print("  %-42s %2d words  digits=%-18s %s" % (h[:42], n, digits or "-", tb or "QUAL"))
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
