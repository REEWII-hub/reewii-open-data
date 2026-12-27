# -*- coding: utf-8 -*-
"""答案块第六十二批（batch 62）：10 定性（风格/家具件，各用不同判断框架）。用法: python scripts\write_answer_blocks_batch62.py [inspect|apply]"""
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
 ("mid-century-modern-home-furniture",
  "Mid-century pieces are judged by proportion rather than size: a sofa back below the window sill, legs that let "
  "the floor run under the piece, and one strong shape per wall instead of three. Write the three measurements down before you shop.",
  None, None),

 ("mid-century-modern-dining-room-furniture",
  "A mid-century dining set is picked at the table edge: a slim top that still leaves knee room, chairs whose backs "
  "slide under, and a sideboard that does not crowd the walk to the kitchen. Walk the gap before it is delivered.",
  None, None),

 ("japandi-bedroom-furniture",
  "Japandi bedrooms are bought in fewer pieces: a low platform that keeps the ceiling open, two surfaces for light "
  "rather than five, and a palette quiet enough that the linen carries the colour. Buy the bed first and let the rest wait a month.",
  None, None),

 ("farmhouse-home-furniture",
  "Farmhouse pieces are bought for the wear they will take: a finish that hides a boot scuff, storage built into "
  "the bench rather than added later, and hardware that survives a wet coat. Ask what the finish is, not what the colour is called.",
  None, None),

 ("contemporary-home-furniture",
  "Contemporary furniture is bought as a system: pieces that sit at one height along a wall, a finish repeated in "
  "two rooms, and nothing so shaped that one person cannot move it alone. Pick the wall first, then buy what fits it.",
  None, None),

 ("contemporary-kitchen-furniture",
  "A contemporary kitchen is bought around the working triangle: prep, hob and sink within a step each way, a run "
  "that keeps the dishwasher clear of the aisle, and fronts that wipe down rather than stain. Tape the triangle on the floor first.",
  None, None),

 ("contemporary-dining-room-furniture",
  "Contemporary dining pieces are bought by the sightline: a table that does not block the pass to the kitchen, "
  "chairs that tuck fully under, and a fixture centred on the top rather than the room. Sit down and check the pass behind you.",
  None, None),

 ("rocking-chairs",
  "A rocking chair is bought by the swing it needs: a clear arc behind and in front, runners that do not walk "
  "across a wood floor, and an arm height you can push up from. Rock it twice in the shop before you buy.",
  None, None),

 ("wreath-hangers",
  "A wreath hanger is bought by the door it hangs on: a hook thin enough that the door still closes over it, a "
  "length that puts the wreath at eye level, and a finish that does not mark the paint.",
  None, None),

 ("umbrellas-and-bases",
  "An umbrella and base are bought by the wind they meet: a base heavy enough for the canopy span, a tilt that "
  "clears a table, and a cover that goes back on while the fabric is still wet. Lift the base before you pay for it.",
  None, None),
]

bad = []
for h, t, tb, pg in BLOCKS:
    n = len(t.split())
    digits = "".join(re.findall(r"\d", t))
    print("  %-46s %2d words  digits=%-20s %s" % (h[:46], n, digits or "-", tb or "QUAL"))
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
        print("  %-46s products %5d  block=%s" % (h[:46], n["productsCount"]["count"],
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
