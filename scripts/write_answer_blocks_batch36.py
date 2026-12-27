# -*- coding: utf-8 -*-
"""答案块第三十六批（batch 36）：6 数字 + 4 定性。用法: python scripts\write_answer_blocks_batch36.py [inspect|apply]"""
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
 ("glam-living-room-furniture",
  "Glam seating is bought by depth before finish: a loveseat runs 35 in deep, a standard three-seater 38, a large "
  "one 40, and every one of them still needs 36 in of front walkway and 6 in at the end for the arm. Sequins do not "
  "change geometry.",
  "sofa-seat-room.csv", "/pages/sofa-sizes"),

 ("kitchen-islands-and-carts-cart",
  "A cart is a temporary island and gets measured with the same aisle: 42 in where one person works, 36 in where "
  "nobody stands, and 44 in plus 12 in of overhang if stools pull up to it. On casters it needs the aisle wide "
  "enough to move, not just to stand.",
  "kitchen-island-aisle.csv", "/pages/kitchen-island-aisle-width"),

 ("post-lights",
  "A post light is placed at the walk, not at the property line: keep it 66 to 72 in above grade so the light lands "
  "on the path instead of in your eyes, repeat it along the run, and put nothing between the post and the step you "
  "actually use.",
  "lighting-placement.csv", "/pages/lighting-placement"),

 ("headboards",
  "A headboard is bought with the mattress depth in mind: Queen is 60 by 80, and a 3 in headboard pushes the "
  "footprint to 83 in deep on the same 64 in frame width, which is the number that decides whether the bedroom door "
  "still opens.",
  "mattress-sizes.csv", "/pages/mattress-sizes"),

 ("string-and-led-strip-lights",
  "Strip light under a cabinet is set by the counter, not by the shelf: keep it 18 to 24 in back from the front edge "
  "so the beam lands on the work, and hold 36 to 48 in where the wall is being washed. Too far forward and you are "
  "lighting the floor.",
  "lighting-placement.csv", "/pages/lighting-placement"),

 ("glam-cabinet",
  "A glam cabinet is deeper than the console it replaces: 20 in for a bar cabinet at 36 in high against 16 in for a "
  "standard sideboard, and both still want 36 in of service zone plus 36 in of walkway. Check depth before mirrors.",
  "sideboard-depth.csv", "/pages/sideboard-depth"),

 ("ornaments",
  "Ornaments are hung where the branch holds them, not where the gap is: one per tip, the heavy ones low and near "
  "the trunk, and nothing on a limb that already leans. Store them by size, because next year the tree will be a "
  "different shape.",
  None, None),

 ("flameless-candles",
  "A flameless candle is bought by the flicker and the timer: the good ones fade rather than blink, the timer should "
  "be settable to the hour you actually sit down, and the battery door should not show. Group them at one height or "
  "the illusion breaks.",
  None, None),

 ("garden-supplies",
  "Garden supplies are bought by the season you stop working: gloves that dry, a hose that coils without kinking, "
  "and a trug that carries weight without cutting the hand. Anything battery powered needs a charge cycle you will "
  "still remember in March.",
  None, None),

 ("party-banners",
  "A banner is sized by the wall it has to cross: measure the gap between the trim and the ceiling, keep the ends "
  "clear of the light switch, and pick letters tall enough to read from the doorway. Hung slack, it reads as "
  "laundry.",
  None, None),
]

bad = []
for h, t, tb, pg in BLOCKS:
    n = len(t.split())
    digits = "".join(re.findall(r"\d", t))
    print("  %-42s %2d words  digits=%-16s %s" % (h[:42], n, digits or "-", tb or "QUAL"))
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
