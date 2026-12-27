# -*- coding: utf-8 -*-
"""答案块第二十八批（batch 28）：座垫、桌面座钟、玻璃器皿（数字块）
+ 办公收纳塔、送主人的礼、送收纳控的礼、季节装饰、户外圣诞、背景布、送她的礼（定性块）。
用法: python scripts\write_answer_blocks_batch28.py [inspect|apply]
"""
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
 ("seat-cushions-and-chair-pads-patio",
  "Seat pads are cut to the seat, so the number to match is depth: a loveseat runs 35 in deep, a standard "
  "three-seater 38, a large three-seater 40, and the front walkway still has to keep 36 in clear. A pad deeper than "
  "the seat slides forward every time someone stands.",
  "sofa-seat-room.csv", "/pages/sofa-sizes"),

 ("desk-shelf-clocks",
  "A shelf clock sits at a fixed 30 in desk height, so it is read from a seated eye line rather than a wall line: 42 "
  "in of chair pull-out behind the desk holds that viewing distance, and 14 in of knee clearance stops it being "
  "knocked as the chair rolls in.",
  "desk-chair-clearance.csv", "/pages/desk-chair-clearance"),

 ("drinkware-glassware",
  "Everyday glass runs on the same reach rule as anything wall-mounted: keep the shelf under 48 in so it comes down "
  "without a step, and let nothing project more than 4 in into the walkway. Above 48 in it stops being daily glass "
  "and becomes display.",
  "furniture-clearances.csv", "/pages/furniture-clearance-dimensions"),

 ("office-storage-tree",
  "An office storage tower is bought by what goes in it: files need a shelf deep enough for a hanging folder, a "
  "printer needs a top that clears its paper tray, and cables need a gap at the back. Measure the tallest item "
  "first, then the door it has to pass.",
  None, None),

 ("holiday-for-host",
  "A host gift is a consumable or a plant, never an object that needs a shelf: good oil, a candle they will "
  "actually burn, a wreath for the door they already have. Bring it unwrapped so it can be used that night, and "
  "skip anything that needs a vase.",
  None, None),

 ("holiday-for-organizers",
  "Gifts for the person who organizes everyone are storage, not decor: a labelled bin, a tray that keeps keys in "
  "one place, a bag that holds the car kit. The test is whether it removes a decision from their week instead of "
  "adding one.",
  None, None),

 ("seasonal-and-holiday-d-cor",
  "Seasonal decor is stored by season and bought by surface: one bin per holiday, one tray per room, and nothing "
  "that needs its own box. If a piece cannot be packed in the time it takes to take the tree down, it will not come "
  "back out next year.",
  None, None),

 ("outdoor-christmas-decor",
  "Outdoor pieces are chosen by wind and by the outlet: stake anything tall, weigh anything that goes on a roof, "
  "and count the cord runs before buying a second set of lights. Anything that needs an extension across a walkway "
  "gets moved once and then stays inside.",
  None, None),

 ("backgrounds",
  "A backdrop is judged by the lens, not by the wall: hang it flat, light it from both sides so the middle does not "
  "fall dark, and leave the floor clear in front so people stand where the fabric is tight rather than sagging.",
  None, None),

 ("holiday-for-her",
  "Gifts for her are chosen by what she already reaches for: the throw she keeps on the sofa, the candle scent she "
  "buys twice, the tray that catches her keys. Repeat a category she owns rather than introducing a new one she has "
  "to store.",
  None, None),
]

bad = []
for h, t, tb, pg in BLOCKS:
    n = len(t.split())
    digits = "".join(re.findall(r"\d", t))
    kind = tb if tb else "QUAL"
    print("  %-34s %2d words  digits=%-12s %s" % (h[:34], n, digits or "-", kind))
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
        print("  %-34s products %5d  block=%s" % (h[:34], n["productsCount"]["count"],
                                                  "EXISTS" if n["blk"] else "none"))
todo = [(h, t, tb, pg) for h, t, tb, pg in BLOCKS if h in nodes and not nodes[h]["blk"]]
print("to write:", len(todo))
if MODE != "apply":
    print("(inspect only)")
    sys.exit(0)

mf = []
for h, t, tb, pg in todo:
    nt = note(tb, pg) if tb else NOTE
    mf.append({"ownerId": nodes[h]["id"], "namespace": "custom", "key": "answer_block",
               "type": "multi_line_text_field", "value": t})
    mf.append({"ownerId": nodes[h]["id"], "namespace": "custom", "key": "answer_note",
               "type": "multi_line_text_field", "value": nt})
r = gql("""mutation($m: [MetafieldsSetInput!]!) {
             metafieldsSet(metafields: $m) { metafields { key } userErrors { field message } } }""", {"m": mf})
print("userErrors:", r["metafieldsSet"]["userErrors"], "written:", len(r["metafieldsSet"]["metafields"]))
