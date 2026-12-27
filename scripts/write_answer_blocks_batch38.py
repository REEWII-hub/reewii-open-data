# -*- coding: utf-8 -*-
"""答案块第三十八批（batch 38）：4 数字 + 6 定性。用法: python scripts\write_answer_blocks_batch38.py [inspect|apply]"""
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
 ("close-to-ceiling-lights-cat2",
  "A flush fixture is chosen by the ceiling it clears: hold the diffuser 36 to 48 in off a wall it washes, set row "
  "spacing at half the ceiling height, and keep the bottom edge above the door swing. In a low room the fixture "
  "reads as a shadow.",
  "lighting-placement.csv", "/pages/lighting-placement"),

 ("restaurantkitchen-set",
  "A dining and kitchen set is bought as a pair of numbers: 72 by 36 in seats six at 24 in a place, and the room "
  "needs 144 by 108 in with 36 in of pull-out and 44 in of walkway behind. A set that squeezes the walkway stops "
  "being usable.",
  "dining-table-room.csv", "/pages/dining-table-sizes"),

 ("small-kitchen-appliances",
  "A small appliance needs the door zone, not just the counter: hold 42 in of aisle where someone works, 24 in clear "
  "for an open appliance door, and 36 in for the zone behind that door. The microwave gets the deepest reach of all.",
  "kitchen-island-aisle.csv", "/pages/kitchen-island-aisle-width"),

 ("holiday-string-lights",
  "Festive string is hung to the same lines as any exterior light: 18 to 24 in off the wall so shadows fall behind "
  "it, clips on the fascia rather than the shingle, and 66 to 72 in above a walk where it crosses one. Never across "
  "a door that closes.",
  "lighting-placement.csv", "/pages/lighting-placement"),

 ("automotive-lighting",
  "Vehicle light is chosen by the beam pattern, not the brightness: a cutoff that stays under the mirror of the car "
  "ahead, a colour temperature close to the factory unit so both sides match, and a housing that seals against "
  "weather. Anything else is glare for oncoming traffic.",
  None, None),

 ("outdoor-and-garden-garden-and-planters",
  "A planter is bought by its weight when full: the pot has to be movable empty, the saucer has to hold what drains, "
  "and the base has to sit flat on the surface under it. Anything past a certain size wants a dolly, not a person.",
  None, None),

 ("rolling-pins-baking-tools",
  "A rolling pin is chosen by the dough: a straight pin for pastry that needs even pressure, a tapered one for "
  "circles that thin at the edge, and a French pin for nothing that sticks. Chill it before laminated dough and it "
  "stops fighting back.",
  None, None),

 ("headwear",
  "Headwear is sized by the crown, not the label: measure the circumference above the ears, allow for hair that "
  "changes with the season, and pick a brim that clears the shoulders when you turn. A hat you have to hold is not a "
  "hat.",
  None, None),

 ("cookware-accessories",
  "Cookware accessories are bought after the pan: a lid that fits the rim it was made for, a rack that holds cast "
  "iron, and a utensil that will not scratch the coating it works on. Buy the second pan when the first one is "
  "already full.",
  None, None),

 ("banners-and-streamers",
  "Streamers are placed by the air, not by the wall: keep them clear of the fan, tape both ends rather than the "
  "middle, and leave a gap at the door where a head passes. Anything hung slack in a corridor gets caught on a "
  "shoulder.",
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
