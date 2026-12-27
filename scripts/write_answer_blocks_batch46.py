# -*- coding: utf-8 -*-
"""答案块第四十六批（batch 46）：5 数字 + 5 定性。用法: python scripts\write_answer_blocks_batch46.py [inspect|apply]"""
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
 ("bed-blankets",
  "A blanket is bought to the mattress width, not to the bed frame: twin 38 in, full 54, queen 60, king 76, and "
  "the frame adds 2 in of rail a side, so a throw cut for a full leaves a queen short at both edges.",
  "mattress-sizes.csv", "/pages/mattress-sizes"),

 ("pendants-drops-finials",
  "A pendant over a table is set from the tabletop, not the ceiling: 30 in above a dining table, 30 to 36 above an "
  "island, and 3 in higher for every foot of ceiling over 8 ft, or the whole room reads as low.",
  "lighting-placement.csv", "/pages/lighting-placement"),

 ("side-tables",
  "A side table is placed off the sofa end, not off the wall: 6 in clear at the arm so it does not crowd the "
  "cushion, 36 in of walkway in front for legs and a tray, and a top that still lands inside reach of the seat.",
  "sofa-seat-room.csv", "/pages/sofa-seat-room"),

 ("lighted-exit-signs",
  "An exit sign is set to the door it marks: centre it 66 to 72 in above the floor, 6 to 12 in in from the casing, "
  "and keep it out of the door swing so the leaf never clips the sign.",
  "lighting-placement.csv", "/pages/lighting-placement"),

 ("dining-and-kitchen-kitchen-pantry",
  "A pantry is laid out as a work aisle before it is fitted with shelves: 42 in where two people pass with a tray, "
  "36 in where it is only a walk-through, and 48 in if a stool sits at the end of the run.",
  "kitchen-island-aisle.csv", "/pages/kitchen-island-aisle"),

 ("deck-boxes-and-yard-storage",
  "A deck box is bought by what it has to hide, not by the deck: a lid that stays up on its own when both hands are "
  "full, a floor that drains, and a seat top rated for two adults rather than one.",
  None, None),

 ("food-preparation-beverage-appliances",
  "Counter appliances are bought by the outlet and the cupboard they must clear: a base that fits under the upper "
  "cabinet, a cord long enough for the nearest socket, and a footprint that leaves the work triangle intact. Check "
  "the tallest carafe against the tap before checkout.",
  None, None),

 ("spinners",
  "A wind spinner is placed where the wind actually arrives: past the corner of the house rather than under the "
  "eaves, on a pole that clears the shrubs, and with a bearing that turns in a light breeze instead of a gale.",
  None, None),

 ("candleholders-and-lanterns-warmer",
  "A lantern warmer is set by the surface it heats, not by the scent: enough room above the candle for the wax to "
  "pool, a base that cannot tip on a cloth runner, and one warmer per room so scents never compete.",
  None, None),

 ("christmas-garlands",
  "A garland is bought by the run it has to cover: one and a half times the mantel or railing so it can be doubled "
  "back, wired rather than tied at the ends, and lights tested before it goes up rather than after.",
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
