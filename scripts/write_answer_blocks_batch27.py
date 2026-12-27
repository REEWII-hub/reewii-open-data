# -*- coding: utf-8 -*-
"""答案块第二十七批（batch 27）：置物篮、灯带、光纤灯、特色灯具（数字块）
+ 烛台灯笼、圣诞树收纳、包装收纳、秋季客厅、软装点缀、节日礼品（定性块）。
用法: python scripts\write_answer_blocks_batch27.py [inspect|apply]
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
 ("shelf-baskets-1",
  "A basket has to sit inside the shelf, not on it: a 10 in bookcase leaves 9 in once the inch of back clearance "
  "is taken, a 14 in media shelf leaves 13, and a 16 in display shelf 15. The aisle in front still needs 36 in, or "
  "42 beside a deeper unit.",
  "bookshelf-depth.csv", "/pages/bookshelf-depth-sizes"),

 ("led-strip-lights",
  "Strip light in a cove behaves like recessed light: centres space at half the ceiling height, so an 8 ft ceiling "
  "repeats every 48 in, set 18 to 24 in off the wall so the wash lands on the wall rather than the ceiling.",
  "lighting-placement.csv", "/pages/lighting-placement"),

 ("fiber-optic-lights",
  "Fiber-optic strands are accent light, so they space like a wall wash: 36 to 48 in between centres, 18 to 24 in "
  "off the wall, which keeps the sparkle even instead of pooling. Hold that spacing and a bundle reads as a run "
  "rather than a dot.",
  "lighting-placement.csv", "/pages/lighting-placement"),

 ("novelty-and-specialty-lights",
  "Specialty and novelty fixtures hang at sconce height: 60 to 66 in above the floor in a living room, 48 to 60 in "
  "beside a bed so the shade clears the mattress, 66 to 72 in beside an entry door. Anything lower turns into glare "
  "at furniture level.",
  "lighting-placement.csv", "/pages/lighting-placement"),

 ("candleholders-and-lanterns",
  "Candleholders are bought by flame clearance: glass hurricanes for a draught, open trays for a table centre, "
  "lanterns for a step or a porch where wind is the problem. Whatever the style, nothing sits under a shelf or "
  "beside a curtain.",
  None, None),

 ("tree-storage",
  "Tree storage is a box problem before it is a decor problem: measure the disassembled tree and the shelf it will "
  "live on, then buy the bag that matches, with a handle and a label facing out. A tree that needs two people to "
  "store stays up too long.",
  None, None),

 ("gift-wrap-storage",
  "Wrap storage works when the roll stays horizontal and the paper stays flat: a hanging roll bin, a lid for the "
  "tape, and one box for ribbon and tags. Anything that has to be unrolled to be identified gets bought twice in "
  "December.",
  None, None),

 ("fall-living-room",
  "A fall living room is a textile swap, not a shopping list: a heavier throw, two pillow covers in place of summer "
  "linen, one amber light source. Keep the palette to the rug already on the floor, so the season reads without "
  "repainting the room.",
  None, None),

 ("home-decor-accents",
  "Accents are the last layer, so buy them to the room's existing contrast: one metal, one texture, one living "
  "thing per surface. Three accents on a console read as a collection; six read as clutter, and the sixth is the "
  "one that never finds a home.",
  None, None),

 ("holiday-gifts",
  "Holiday gifting is a routing problem: group by household rather than by person so one box ships once, and keep "
  "the receipt with the order number inside it. Anything that needs a size or a plug is the gift that becomes a "
  "January errand.",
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
