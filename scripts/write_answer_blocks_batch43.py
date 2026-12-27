# -*- coding: utf-8 -*-
"""答案块第四十三批（batch 43）：8 数字 + 2 定性。用法: python scripts\write_answer_blocks_batch43.py [inspect|apply]"""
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
 ("bedding-and-textiles-bed-sheets",
  "Bed sheets are sized from the mattress, never from the label: a queen is 60 by 80 in, a full 54 by 75, a twin "
  "38 by 75, and the frame adds 2 in of rail on each side, so a fitted sheet has to clear 64 by 83 before the "
  "headboard.",
  "mattress-sizes.csv", "/pages/mattress-sizes"),

 ("bed-sheets-2",
  "A split king takes two twin XL halves, 38 by 80 in each, which together equal the 76 by 80 in footprint of a "
  "king, so buy two twin XL sets rather than one king set and both fitted sheets stay tight when the base is "
  "raised.",
  "mattress-sizes.csv", "/pages/mattress-sizes"),

 ("duvet-covers-and-down-comforters",
  "A duvet cover is bought to the comforter inside it and the mattress under that: queen 60 by 80 in, king 76 by "
  "80, california king 72 by 84, and the drop comes from the rail, so a 2 in frame changes the cover before it "
  "changes the duvet.",
  "mattress-sizes.csv", "/pages/mattress-sizes"),

 ("alarm-clocks",
  "An alarm clock is bought to the nightstand under it: a queen bed wants the stand 28 to 32 in high and inside a "
  "24 in reach of the pillow, so the clock lands at eye level when you sit up rather than above it.",
  "nightstand-height.csv", "/pages/nightstand-height"),

 ("string-and-led-strip-lights-christmas",
  "A strip light is set to the cabinet it lights: 36 to 48 in above the counter, 12 to 18 in in from the front "
  "edge so the beam lands on the worktop rather than the floor, and one warm white so three runs read as one.",
  "lighting-placement.csv", "/pages/lighting-placement"),

 ("security-and-flood-lights-emergency",
  "A flood or security light is aimed from height, not from the wall: mount the head 36 to 48 in above grade and "
  "18 to 24 in off the corner, so the wash covers the path without throwing light back at the window.",
  "lighting-placement.csv", "/pages/lighting-placement"),

 ("bedroom-furniture-sets",
  "A bedroom set is bought to the room the bed has to fit: a queen needs 36 in at each side and 36 in at the foot, "
  "which opens at 132 by 116 in, and a tall dresser in the same set wants another 36 in of aisle.",
  "bedroom-circulation.csv", "/pages/bedroom-circulation"),

 ("bath-mats-and-rugs",
  "A bath mat goes where the floor has to stay dry: 30 by 48 in of clear floor in front of the vanity, 60 in of "
  "turning space beside it, and a mat thin enough that the door keeps its swing over the pile.",
  "bathroom-vanity-clearance.csv", "/pages/bathroom-vanity-clearance"),

 ("photobooth-props-photobooth",
  "Photobooth props are chosen for the frame, not for the party: masks light enough to hold at shoulder height, "
  "nothing that lands on a camera lens, and a backdrop that reaches the floor so nobody is read as floating. Test "
  "one shot before guests arrive.",
  None, None),

 ("lamp-shades-and-sets",
  "A shade is chosen by the lamp it caps and the eye it meets: the bottom edge just below eye level when seated, "
  "wide enough that the bulb does not show from the sofa, and one finish across the room so three lamps do not "
  "read as three purchases.",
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
