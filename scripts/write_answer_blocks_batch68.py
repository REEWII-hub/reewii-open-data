# -*- coding: utf-8 -*-
"""答案块第六十八批（batch 68）：1 数字 + 9 定性。用法: python scripts\write_answer_blocks_batch68.py [inspect|apply]"""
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
 ("bedroom-wardrobes-and-storage",
  "A wardrobe needs 24 in of clear interior depth on the rod, a 26 in footprint behind sliding leaves, and 48 in "
  "where a 24 in hinged door swings out; the rod sits at 60 in with a 14 in shelf above.",
  "wardrobe-closet-depth.csv", "/pages/closet-depth"),

 ("industrial-living-room-furniture",
  "Industrial living room pieces are bought by the room they have to live in: a steel frame that ends before the "
  "walkway, a finish that hides a scuff, and cushioning that makes the metal worth sitting on. Sit in it; a frame that rocks stays rattly.",
  None, None),

 ("traditional-dining-room-tables",
  "A traditional dining table is bought by the leaves it adds: a closed size that still seats the household, an "
  "extension that clears the sideboard, and legs placed so nobody straddles one at dinner. Measure the room with both leaves in.",
  None, None),

 ("string-and-led-strip-lights-outdoor",
  "Outdoor string lights are bought by the run they have to cross: a voltage drop at the far end, sockets rated for "
  "rain, and a mounting height that keeps the bulbs out of a mower or a raised glass. Count the run before buying the reel.",
  None, None),

 ("shelf-baskets",
  "Shelf baskets are bought by the shelf they sit on: a height that still clears the shelf above, a weave that does "
  "not snag knitwear, and handles strong enough to pull a loaded basket out one-handed. Take one shelf height to the shop.",
  None, None),

 ("recliners-massage-chairs",
  "A recliner is bought by the wall behind it: the recline arc needs floor space the catalogue rarely states, plus "
  "room to stand up, and a plug within reach of the cord it ships with. Tape the arc on the floor before delivery.",
  None, None),

 ("other-games-and-recreation",
  "Games and recreation pieces are bought by the table they leave: a footprint that stores flat, a surface that "
  "survives a drink, and parts that can be replaced one at a time rather than as a set. Check the storage height against the shelf.",
  None, None),

 ("living-room-accent-and-misc",
  "Living room accents are bought by the surfaces they land on: a weight that will not slide off a console, a "
  "colour that repeats something already in the room, and a size that reads from the doorway. Put it down and walk four steps back.",
  None, None),

 ("japandi-dining-room-tables",
  "A Japandi dining table is bought by the grain and the gap: a top that keeps one visible line, an apron shallow "
  "enough for knees, and a finish that will not ring where a hot pan lands. Ask what the top does under heat.",
  None, None),

 ("gazebos",
  "A gazebo is bought by the ground it stands on: footplates that can be pegged or weighted, a roof height that "
  "sheds rain away from the seating, and a frame that survives the second season of wind. Read the wind rating, not the picture.",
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
