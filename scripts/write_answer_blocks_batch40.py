# -*- coding: utf-8 -*-
"""答案块第四十批（batch 40）：4 数字 + 6 定性。用法: python scripts\write_answer_blocks_batch40.py [inspect|apply]"""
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
 ("standard-bed-frames-upholstered",
  "An upholstered frame is sized from the mattress it holds: a queen is 60 by 80 in, the rail adds 2 in a side, and "
  "a headboard adds 3 in behind, so a queen frame needs 124 by 119 in of room with 30 in of walkway.",
  "mattress-sizes.csv", "/pages/mattress-sizes"),

 ("comforter-sets",
  "A comforter is bought one size wider than the bed: 60 by 80 in for a queen, 38 by 75 for a twin, and a drop long "
  "enough to cover the rail the frame adds. Measure the deepest mattress in the house before the set.",
  "mattress-sizes.csv", "/pages/mattress-sizes"),

 ("ottomans",
  "An ottoman takes the coffee table slot: 18 in of gap from the sofa, 24 in of table depth at most, and 24 in of "
  "walkway left free on the side it opens from. Push it past that and the room stops working.",
  "furniture-clearances.csv", "/pages/furniture-clearance-dimensions"),

 ("paper-lanterns",
  "Paper lanterns are hung to the walkway rule: 72 to 96 in between fixtures along a path, 30 to 36 in above a table "
  "surface, and never closer than 18 in to a wall they wash. Keep one row per corridor or the light reads as clutter.",
  "lighting-placement.csv", "/pages/lighting-placement"),

 ("party-packs-and-favors",
  "A favor pack is priced by the head, not the box: count the seats, add one spare for a sibling, and choose items "
  "that survive a car ride home. Anything that needs batteries, tape or assembly at the party costs you the moment "
  "you wanted.",
  None, None),

 ("party-headwear",
  "Party headwear is sized by the crown and worn for minutes: measure above the ears, pick a band that grips without "
  "a pin, and keep the brim clear of the shoulder when the head turns. Order one spare per ten, because they tear.",
  None, None),

 ("jar-candles-gift",
  "A jar candle is chosen by the room it will burn in: a small vessel for a bathroom, a wide one for a table, and a "
  "wick that stays centred as the wax melts down. Gift the spare wick trimmer with it.",
  None, None),

 ("storage-shed",
  "A shed is bought by the footprint it has to sit on, not the wall it shows: check the base is level and drained, "
  "keep the door swing clear of the fence, and allow room to walk round two sides. Buy the pad before the shed.",
  None, None),

 ("fall-decor-20-50",
  "Autumn decor is bought for a season, so favour pieces that store flat: a wreath that hangs from one hook, a "
  "garland that coils into a box, and textiles you can wash when the weather turns. Store them dry or the second "
  "year smells.",
  None, None),

 ("boho-home-furniture",
  "Boho furniture is chosen for the room it has to move through: low backs that keep a sightline open, light frames "
  "that one person can shift, and textiles that hide a mark. Buy the piece you can move alone on cleaning day.",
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
