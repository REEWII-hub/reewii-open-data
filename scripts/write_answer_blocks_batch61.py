# -*- coding: utf-8 -*-
"""答案块第六十一批（batch 61）：10 个风格集合，全部落数字块（每块一张不同表 / 不同侧面）。
用法: python scripts\write_answer_blocks_batch61.py [inspect|apply]"""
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
 ("mid-century-modern-living-room-furniture",
  "Mid-century living rooms are built on a low sofa: a 34 to 38 in seat depth with 36 in of walking room in "
  "front, and 18 in between the sofa and the coffee table before anyone sits down. Keep the back below the sill.",
  "sofa-seat-room.csv", "/pages/sofa-seat-room"),

 ("farmhouse-living-room-furniture",
  "A farmhouse living room is sized around the coffee table: an 84 in three-seat sofa takes a 42 to 56 in table, "
  "with 18 in of gap and 24 in of walkway past the far side. Pull the table in before the rug is laid.",
  "coffee-table-room.csv", "/pages/coffee-table-room"),

 ("contemporary-living-room-furniture",
  "Contemporary living rooms start at the screen: a 65 in set wants 78 to 106 in to the sofa, a 38 in sofa depth "
  "and 24 in of walkway, which sets the wall about 168 in from the set. Mount the centre at 42 in.",
  "tv-viewing-distance.csv", "/pages/tv-viewing-distance"),

 ("japandi-home-furniture",
  "Japandi furniture asks for less and fits it better: a 36 in clear path through the room, 18 to 24 in at the "
  "foot of a bed, and 14 to 18 in between a sofa and its table. Count the door swings before the layout.",
  "furniture-clearances.csv", "/pages/furniture-clearances"),

 ("industrial-dining-room-furniture",
  "An industrial dining table is planned per seat: 24 in of edge for each person, 36 in of pull-out, and 44 in "
  "behind the chairs for passing plates, so six at 72 by 36 wants 144 by 108. Measure the pass first.",
  "dining-table-room.csv", "/pages/dining-table-room"),

 ("farmhouse-dining-room-furniture",
  "A farmhouse dining room is judged at the wall: 30 in of chair pull-out clears the table edge, 36 in leaves 6 in "
  "behind a seated diner, and 60 in lets someone walk past the whole run. Test it with the sideboard placed.",
  "dining-chair-pullout.csv", "/pages/dining-chair-pullout"),

 ("contemporary-bedroom-furniture",
  "A contemporary bedroom is measured from the bed: a queen at 60 by 80 leaves 132 by 116 in of floor with 36 in of "
  "aisle, and 24 in is the tight number in a guest room. Count the wardrobe door swing too.",
  "bedroom-circulation.csv", "/pages/bedroom-circulation"),

 ("farmhouse-bedroom-furniture",
  "Farmhouse bedroom pieces need room to open: a dresser at 18 to 20 in deep with 12 in beside it, 30 in of "
  "walkway, and 24 in beside a chest taller than 40 in. Pull every drawer open before settling the plan.",
  "dresser-clearance.csv", "/pages/dresser-clearance"),

 ("mid-century-modern-bedroom-furniture",
  "Mid-century nightstands sit low: 28 to 32 in at a queen mattress, 18 to 24 in wide and 14 to 16 in deep, with "
  "the top no more than 24 in from the pillow edge. Check the lamp base clearance behind it.",
  "nightstand-height.csv", "/pages/nightstand-height"),

 ("farmhouse-kitchen-furniture",
  "Farmhouse kitchen furniture is set by the aisle: 42 in for one cook working, 48 in for two, 36 in for pure "
  "passage, and 44 in plus a 12 in overhang where stools go. Walk the aisle with the dishwasher open.",
  "kitchen-island-aisle.csv", "/pages/kitchen-island-aisle"),
]

bad = []
for h, t, tb, pg in BLOCKS:
    n = len(t.split())
    digits = "".join(re.findall(r"\d", t))
    print("  %-46s %2d words  digits=%-24s %s" % (h[:46], n, digits or "-", tb or "QUAL"))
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
