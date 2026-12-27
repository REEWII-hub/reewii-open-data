# -*- coding: utf-8 -*-
"""答案块第五十六批（batch 56）：1 数字 + 9 定性。用法: python scripts\write_answer_blocks_batch56.py [inspect|apply]"""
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
 ("sideboards-and-buffets-white",
  "A white sideboard is bought by its depth before its width: 16 in standard and 18 in on a long piece leave the 36 "
  "in of service space in front, so a 60 by 16 by 34 model still fits a hall.",
  "sideboard-depth.csv", "/pages/sideboard-depth"),

 ("bedroom-lighting",
  "Bedroom lighting is planned from the bed out: a pair of reading lights switched at the mattress rather than the "
  "door, a ceiling layer on a dimmer, and no beam aimed at the mirror you use at night. Put a switch within reach of the pillow.",
  None, None),

 ("living-room-lighting",
  "Living room lighting is layered rather than centred: a ceiling layer for cleaning, a floor or table lamp at each "
  "seating end, and a dimmer on everything so the room can drop after dinner without a second trip to the switch.",
  None, None),

 ("cat-supplies",
  "Cat supplies are bought by the cat and the traffic: a litter tray long enough to turn around in, a scratching "
  "post tall enough to stretch full length, and a bed set off the draught from the door. Wash the tray daily rather than weekly.",
  None, None),

 ("baking-sifters",
  "A sifter is bought by the flour it handles: a mesh fine enough for icing sugar, a crank or squeeze that works "
  "with one hand, and a bowl wide enough that the flour lands inside rather than on the counter.",
  None, None),

 ("wind-chimes-and-bells-bell",
  "A bell is bought by the door it hangs on: a tone that carries to the back of the house without startling a "
  "visitor, a clapper that swings on a light push, and a mount that holds through a windy week.",
  None, None),

 ("lighting-accessories-1",
  "Lighting accessories are bought by the fitting they extend: a dimmer rated for the load rather than the wattage "
  "on the box, a cord measured to the socket rather than guessed, and a shade ring that matches the harp you already own.",
  None, None),

 ("flowers-plants",
  "Faux flowers and plants are bought by the light in the room: a leaf that reads green in a north corner, a stem "
  "that holds its shape out of the box, and a pot weight that keeps a tall stem upright.",
  None, None),

 ("outdoor-statues",
  "An outdoor statue is bought by the weather it will take: a stone or resin that frost does not split, a base that "
  "sits on gravel without tipping, and a size read from the path rather than the window. Bring the dimensions out with you.",
  None, None),

 ("candleholders-and-lanterns-candlestick",
  "A candlestick is bought by the candle it holds: a cup wide enough that wax does not run onto the table, a base "
  "heavy enough for a taper, and a height that keeps the flame below eye level when seated.",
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
