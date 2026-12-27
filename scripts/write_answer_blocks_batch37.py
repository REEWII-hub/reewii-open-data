# -*- coding: utf-8 -*-
"""答案块第三十七批（batch 37）：3 数字 + 7 定性。用法: python scripts\write_answer_blocks_batch37.py [inspect|apply]"""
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
 ("street-area-lighting",
  "Area light is set to the surface under it, not to the height of the pole: keep the beam 36 to 48 in off a wall it "
  "washes, set row spacing at half the mounting height, and aim the head down rather than across. Aimed level, it "
  "becomes glare for the next property.",
  "lighting-placement.csv", "/pages/lighting-placement"),

 ("outdoor-heating-1",
  "A patio heater is a clearance object before it is a comfort object: keep 36 in of clear floor around the base, "
  "let nothing hang within 4 in of the head, and stand it where the walkway still passes. Heat that has to cross a "
  "chair is heat you never feel.",
  "furniture-clearances.csv", "/pages/furniture-clearance-dimensions"),

 ("furniture-sets",
  "A set is priced as one thing and placed as five: 36 in of walkway between facing pieces, 14 to 18 in from a sofa "
  "front to the coffee table edge, and nothing projecting past 4 in into the route. Buy the set for the room you can "
  "walk through.",
  "furniture-clearances.csv", "/pages/furniture-clearance-dimensions"),

 ("wall-lights-and-sconces",
  "A sconce is chosen by what sits next to it: a pair flanks a mirror at eye height, a single one sits over a stair "
  "where the hand goes, and a reading light hangs lower than the door trim. Wire it before the drywall, or live with "
  "the cord.",
  None, None),

 ("candles",
  "Candles are bought by the holder you already own: a taper needs a socket that grips, a pillar needs a plate wider "
  "than its base, and a votive needs a cup so wax does not weld to the shelf. Scent rises, so a low candle scents "
  "less of the room.",
  None, None),

 ("artificial-plants-and-trees-tree",
  "A faux tree is bought by the corner it fills: check the height against the ceiling and the canopy against the "
  "light, and pick a trunk with a bend rather than one standing to attention. Anything over head height wants a "
  "weighted pot.",
  None, None),

 ("artificial-plants-and-trees-flower",
  "Faux stems are bought one vase at a time: measure the neck, then the height above it so the flowers sit just past "
  "the rim. A bunch that has to be forced into the neck will lean, and leaning reads as fake from the doorway.",
  None, None),

 ("novelty-lamps-lantern",
  "A lantern lamp is a mood piece with a job: it needs to clear the switch beside it, throw light downward rather "
  "than through the sides, and take a bulb warm enough that faces do not go grey. Battery versions belong where no "
  "cord can reach.",
  None, None),

 ("kitchen-fixtures",
  "Kitchen fixtures are replaced in the order they fail: the tap cartridge first, then the spray head, then the "
  "supply lines, because anything deeper means opening the wall. Photograph the connections before you take them "
  "apart, and shut the supply off at the valve rather than the main.",
  None, None),

 ("kitchen-faucets",
  "A faucet is bought by the sink and the hole count: measure the deck from backsplash to rim, count the holes, and "
  "check spout reach against the bowl centre. A tall arc over a shallow sink splashes every time the water runs.",
  None, None),
]

bad = []
for h, t, tb, pg in BLOCKS:
    n = len(t.split())
    digits = "".join(re.findall(r"\d", t))
    print("  %-42s %2d words  digits=%-14s %s" % (h[:42], n, digits or "-", tb or "QUAL"))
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
