# -*- coding: utf-8 -*-
"""答案块第三十九批（batch 39）：3 数字 + 7 定性。用法: python scripts\write_answer_blocks_batch39.py [inspect|apply]"""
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
 ("outdoor-and-garden-patio-furniture",
  "Patio seating is laid out to the clearances a living room needs: 14 to 18 in from sofa to coffee table, 36 in of "
  "walkway where people pass, and 4 in allowed for anything hung on the wall behind. A set that leaves less turns the "
  "terrace into an obstacle course.",
  "furniture-clearances.csv", "/pages/furniture-clearance-dimensions"),

 ("bedding",
  "Bedding is bought to the mattress, not the label: a queen is 60 by 80 in, a twin 38 by 75, and the frame adds 2 in "
  "a side, so the cover has to be wider than the bed before anything tucks. Buy for the deepest mattress you own.",
  "mattress-sizes.csv", "/pages/mattress-sizes"),

 ("torches",
  "Path lighting is spaced like any other: 72 to 96 in between fixtures along a walk, 18 to 24 in off the edge so the "
  "beam lands on the path and not the lawn, and a head height that clears a shoulder. A torch set closer than that "
  "reads as a runway.",
  "lighting-placement.csv", "/pages/lighting-placement"),

 ("party-and-celebration-party-packs-and-favors",
  "A favor pack is planned backwards from the table: count the seats first, add a spare for every child who arrives "
  "with a sibling, and pick items that can be eaten or used on the day. Anything that needs assembling at the party "
  "costs you the moment you wanted.",
  None, None),

 ("balloons-number",
  "Numbered balloons are chosen by the ceiling, not the colour: measure the height the arch has to clear, keep the "
  "knot line straight so the numbers read in order, and weigh the base before the first one is filled. A garland that "
  "sags in the middle ruins the count.",
  None, None),

 ("wind-chimes",
  "A chime is placed where the air moves and nobody walks: a corner under the eave, a branch clear of the roof line, "
  "or a bracket off a post. Hang it so the striker clears the tubes at rest, and bring it in when the season turns.",
  None, None),

 ("wind-chimes-and-bells-chime",
  "A single chime is tuned against the room it hangs in: a low note carries through a porch, a high one disappears "
  "beside traffic, and the tube length sets both. Match the finish to the weather it sits in, or the sound changes in "
  "a season.",
  None, None),

 ("pillowcases",
  "Pillowcases are bought by the pillow inside them: check the fill before the fabric, allow for a case that shrinks "
  "on the first wash, and keep a spare set per bed. A case that pulls at the corners will not stay on through the "
  "night.",
  None, None),

 ("party-packs-and-favors-birthday",
  "A birthday pack is counted from the guest list, not the box: one per child, one spare for the late arrival, and "
  "nothing smaller than a choke gauge if toddlers are coming. Hand them out at the door, or you spend the party "
  "collecting them.",
  None, None),

 ("outdoor-decor-1",
  "Outdoor decor is chosen for the weather it has to survive: a finish that will not chalk in sun, a base heavy "
  "enough for the wind on that side of the house, and a size that reads from the street without blocking the walk. "
  "Buy once for the exposure.",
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
