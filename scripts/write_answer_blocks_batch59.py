# -*- coding: utf-8 -*-
"""答案块第五十九批（batch 59）：3 数字 + 7 定性。用法: python scripts\write_answer_blocks_batch59.py [inspect|apply]"""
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
 ("platform-beds-twin",
  "A twin platform in a 110 by 111 in footprint needs 120 by 144 in of room once the 36 in aisle is counted, and 24 "
  "in is the tight number when the door sits beside the bed. Put the tall side away from the window.",
  "bedroom-circulation.csv", "/pages/bedroom-circulation"),

 ("platform-beds-full",
  "A full platform takes a 54 by 75 in mattress and a Full XL adds 5 in of length at 54 by 80; both fit the same "
  "frame, so choose the mattress before the headboard goes on and the sheets are opened.",
  "mattress-sizes.csv", "/pages/mattress-sizes"),

 ("modern-dining-room-furniture",
  "A 60 in round seats six and needs a 132 in room, while a 36 in round seats two in 108 in; measure the walkway "
  "behind the chairs rather than the tabletop alone, and leave the leaf out until you need it.",
  "dining-table-room.csv", "/pages/dining-table-room"),

 ("rustic-end-tables",
  "A rustic end table is bought by the sofa arm it sits beside: a top that lands within a hand of the seat height, a "
  "footprint that leaves the walkway open, and a finish that hides a ring from a hot mug.",
  None, None),

 ("holiday-for-him",
  "Gifts for him are bought by the shelf they end up on: a tool that fits a hand rather than a box, a size that "
  "matches what he already wears, and a consumable he will finish before it goes out of date.",
  None, None),

 ("disposable-cookware",
  "Disposable cookware is bought by the oven it goes into: a tray that holds its shape with a roast on it, a coating "
  "that does not mark the roasting tin, and a count that matches the crowd rather than the pack size.",
  None, None),

 ("cleaning-supplies",
  "Cleaning supplies are bought by the surface and the store: a cloth that does not smear glass, a handle that "
  "reaches the top of the shower, and refills that fit the bottle you already own instead of a new one.",
  None, None),

 ("canvas-art-prints",
  "A canvas print is bought by the wall behind it: a depth that sits flat rather than proud of the frame, a colour "
  "proofed against the room light, and a hanging kit rated for the weight of the piece itself.",
  None, None),

 ("umbrella-lights",
  "Umbrella lights are bought by the canopy they clip to: a clamp that grips a rib rather than the fabric, a battery "
  "that lasts a dinner, and a warm tint that does not wash out the food on the table.",
  None, None),

 ("throw-pillow-insert",
  "A throw pillow insert is bought by the cover: a size one step up so the corners fill, a fill that holds its shape "
  "on a sofa arm, and a cover that zips over it without force or a second pair of hands.",
  None, None),
]

bad = []
for h, t, tb, pg in BLOCKS:
    n = len(t.split())
    digits = "".join(re.findall(r"\d", t))
    print("  %-44s %2d words  digits=%-20s %s" % (h[:44], n, digits or "-", tb or "QUAL"))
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
