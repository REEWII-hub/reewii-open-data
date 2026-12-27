# -*- coding: utf-8 -*-
"""答案块第四十七批（batch 47）：5 数字 + 5 定性。用法: python scripts\write_answer_blocks_batch47.py [inspect|apply]"""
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
 ("fire-pits",
  "A fire pit is set like a coffee table you cannot put a tray on: 14 to 18 in from the front of each seat, 36 in "
  "of clear route behind every chair, and a ring no wider than the arc of seating that faces it.",
  "furniture-clearances.csv", "/pages/furniture-clearances"),

 ("clothes-racks",
  "A clothes rack is bought to the floor in front of it: 36 in of working space where a person stands to hang, 6 in "
  "at the rear for the rail, and 30 in of depth once a coat is on the hanger.",
  "laundry-clearance.csv", "/pages/laundry-clearance"),

 ("storage-cabinets-and-lockers-kitchen",
  "A locker bank in a kitchen needs the aisle it eats: 24 in of shelf plus 36 in to stand in makes 60 in, and two "
  "facing banks want 42 in between them before either door swings open, plus the swing itself.",
  "closet-aisle.csv", "/pages/closet-aisle"),

 ("wreaths-garlands-and-swags-garland",
  "A mantel garland hangs on the same rule as the art above it: 8 in of clearance over a 48 in mantel puts its "
  "centre near 71 in, and the drop should stop short of the firebox opening so nothing dangles over the flame.",
  "wall-art-height.csv", "/pages/wall-art-height"),

 ("blankets-and-throws-electric",
  "A dual-control electric blanket for a split king is bought as two twin XL halves, 38 by 80 in each, not as one "
  "king, so each sleeper gets a control, neither half slides across the seam, and two cords run down two sides of "
  "the base.",
  "mattress-sizes.csv", "/pages/mattress-sizes"),

 ("candlestick-holders",
  "Candlesticks are bought by the flame they will hold, not by the room: a cup wide enough that a taper stands "
  "straight, a base heavy enough for a table that gets knocked, and a height that keeps the flame below eye level "
  "when seated.",
  None, None),

 ("outdoor-cooking",
  "Outdoor cooking gear is bought by the fuel and the season: tools long enough to keep a hand clear of the grate, a "
  "cover that breathes so the firebox does not rust, and a station that folds flat for the months it is stored.",
  None, None),

 ("book-lights",
  "A book light is chosen for the page and the sleeper beside it: a clip that does not mark a paperback spine, a "
  "beam narrow enough to stay on the page, and a warm tint so the other side of the bed stays dark.",
  None, None),

 ("baking-pastry-utensils",
  "Pastry utensils are bought one job at a time: a scraper with a straight edge for cutting in, a brush that does "
  "not shed into a wash, and a rolling pin heavy enough to work cold dough without pressing it flat.",
  None, None),

 ("path-and-post-lights-post",
  "A post light is set by the grade it stands in, not by the path: a base that clears the soil line, a head that "
  "throws down rather than out at a window, and a stake deep enough that a mower does not lean it over.",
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
