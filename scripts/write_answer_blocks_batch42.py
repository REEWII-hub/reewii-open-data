# -*- coding: utf-8 -*-
"""答案块第四十二批（batch 42）：4 数字 + 6 定性。用法: python scripts\write_answer_blocks_batch42.py [inspect|apply]"""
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
 ("emergency-light-fixtures",
  "An emergency fixture is hung where its light already is: a wall unit sits 60 to 66 in to its centre above the "
  "floor, a ceiling unit spaces at half the ceiling height and stays 18 to 24 in off the wall, and the test button "
  "must be reachable without a ladder.",
  "lighting-placement.csv", "/pages/lighting-placement"),

 ("tapestries",
  "A tapestry follows the art rule, not the curtain rule: centre it 55 in above the floor over a sofa, 57 in on a "
  "bare hallway wall, and keep 6 to 8 in of clearance above the furniture below. Width runs two-thirds to "
  "three-quarters of that furniture.",
  "wall-art-height.csv", "/pages/wall-art-height"),

 ("comforter-and-bedding-sets",
  "A comforter set is bought to the mattress under it: a queen is 60 by 80 in, a king 76 by 80, the frame adds 2 in "
  "of rail a side and 3 in of headboard, so the drop you need comes from the bed, never from the label.",
  "mattress-sizes.csv", "/pages/mattress-sizes"),

 ("chair-pads",
  "A chair pad changes the seat height it is put on: a 36 in counter wants the seat 24 to 26 in below the surface, an "
  "11 in gap inside the 10 to 12 in rule, so a pad that pushes the gap past 12 in makes the seat too tall.",
  "bar-stool-height.csv", "/pages/bar-stool-height"),

 ("cookie-cutters-stamps",
  "Cookie cutters and stamps are picked by the dough they will meet: a thin sharp edge for shortbread, a deeper "
  "cutter with a release plunger for gingerbread, and a stamp pressed once rather than rocked. Wash and dry them "
  "before the first batch.",
  None, None),

 ("decorative-wreath-storage",
  "Wreath storage is bought by the wreath, not by the shelf: a box deep enough that the branches are not crushed, a "
  "lid that holds shape without weight, and one box per season so nothing has to be unwound twice. Tape the hanger "
  "inside the lid.",
  None, None),

 ("balloons-foil",
  "Foil balloons behave unlike latex: inflate them the morning of the party, keep them off hot ceilings and out of "
  "sun, then store them flat and uncreased. Most carry a one-way valve, so a straw can refill them for a second "
  "occasion.",
  None, None),

 ("outdoor-and-garden-fire-pits-and-grills",
  "A fire pit or grill is placed for the people around it, not for the patio: clear of low branches and vinyl "
  "siding, on a hard level surface, with room behind every seat to push a chair back without stepping into the ring. "
  "Check local burn rules first.",
  None, None),

 ("holiday-decorations",
  "Holiday decorations are stored by the room they return to: one box per zone, cords coiled and labelled with the "
  "room they serve, and anything that plugs in kept out of attic heat. Photograph the finished mantel before you "
  "take it down.",
  None, None),

 ("diffusers-and-oils-oil",
  "A reed diffuser is set by airflow rather than by scent strength: out of direct sun, away from a vent, reeds "
  "flipped once a week, and more reeds for a bigger room. Store oils upright and capped, out of reach of pets and "
  "children.",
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
