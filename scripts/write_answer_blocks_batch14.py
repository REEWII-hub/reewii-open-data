# -*- coding: utf-8 -*-
"""答案块第十批（batch 14）：吊灯、投光灯、衣帽间收纳、洗衣房、书桌、沙发套、Queen 床套组、
柜类两个门窗型、餐椅。数字全部对回 CSV。
用法: python scripts\\write_answer_blocks_batch14.py [inspect|apply]
"""
import csv, io, json, os, sys, urllib.parse, urllib.request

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
            "concept DOI 10.5281/zenodo.25243603), table page %s; verified 2026-12-20."
            % (table, len(rows_of(table)), page))


BLOCKS = [
 ("chandeliers",
  "A chandelier or pendant over a dining table hangs 30 in above the tabletop, which is 60 in off the floor "
  "at a standard 30 in table. Raise it 3 in per foot of ceiling above 8 ft, so a 10 ft ceiling takes it to "
  "66 in.",
  "lighting-placement.csv", "/pages/lighting-placement"),

 ("flood-security-lights",
  "Wall-washing a facade with floodlights follows the same setback as recessed downlights: 18 to 24 in out "
  "from the wall and 36 to 48 in apart, measured on centre. Set them closer to the wall and the cones scallop; "
  "wider apart and the band breaks between fixtures.",
  "lighting-placement.csv", "/pages/lighting-placement"),

 ("japandi-storage-cabinets",
  "A single rod at 24 in of hang depth needs a 36 in aisle, making the closet 60 in wide with no slack. Drop "
  "the aisle to 30 in and it still works for one person but is tight; 24 in is blocked.",
  "closet-aisle.csv", "/pages/closet-aisle"),

 ("bath-and-laundry",
  "A front-load washer is 27 in wide and 30 in deep, and it needs 6 in behind for the hoses plus 1 in each "
  "side, so the closet is 29 in wide and 72 in deep once the door has 36 in to swing.",
  "laundry-clearance.csv", "/pages/laundry-clearance"),

 ("office-storage-light",
  "A 36 in writing desk is 24 in deep and 30 in high, and it wants 42 in of chair pull-out plus 36 in of "
  "passage behind; add the 24 in desk and the room has to be 102 in deep.",
  "desk-chair-clearance.csv", "/pages/desk-chair-clearance"),

 ("sofa-slipcovers",
  "A standard three-seat sofa is 84 in wide and 38 in deep, so a slipcover has to clear 38 in around the back "
  "and arms, not the 35 in of a loveseat. Allow 36 in of walkway in front and the room depth is 74 in.",
  "sofa-seat-room.csv", "/pages/sofa-sizes"),

 ("queen-size-bed-sets",
  "A queen is 60 by 80 in, and with 36 in accessible aisles on both sides and at the foot it needs 132 by 116 "
  "in, so the room is 144 by 156 in with 12 and 40 in of slack. A 10 by 10 ft room cannot take it.",
  "bedroom-circulation.csv", "/pages/bedroom-circulation"),

 ("modern-cabinets",
  "A reach-in with a 30 in hinged door keeps 24 in of interior depth, but the leaf needs 30 in of clear floor "
  "in front, so the real footprint is 54 in and the cabinet cannot face a bed foot.",
  "wardrobe-closet-depth.csv", "/pages/closet-depth-sizes"),

 ("japandi-shoe-cabinet",
  "Bifold doors on a 72 in opening stand about 5.5 in off the wall per pair and 11 in for a four-panel set, so "
  "the footprint becomes 37 in against 26 in with sliders. That 11 in is the whole difference in a narrow "
  "entry.",
  "wardrobe-closet-depth.csv", "/pages/closet-depth-sizes"),

 ("dining-chairs",
  "A chair needs 30 in of pull-out to clear the table edge, so a table edge 24 in off the wall leaves a 6 in "
  "deficit and no way to sit down. At 30 in the chair clears the edge but the person behind it still has "
  "nowhere to pass.",
  "dining-chair-pullout.csv", "/pages/dining-chair-pullout"),
]

bad = [(h, len(t.split())) for h, t, _, _ in BLOCKS if not (40 <= len(t.split()) <= 60)]
for h, t, tbl, pg in BLOCKS:
    print("  %-38s %2d words  %-28s %2d rows  %s" % (h[:38], len(t.split()), tbl, len(rows_of(tbl)), pg))
if bad:
    print("OUT OF RANGE, abort:", bad)
    sys.exit(1)

q = '{ collections(first: 25, query: %s) { nodes { id handle title productsCount { count } ' \
    'blk: metafield(namespace: "custom", key: "answer_block") { value } } } }' % json.dumps(
        " OR ".join("handle:%s" % h for h, *_ in BLOCKS))
nodes = {n["handle"]: n for n in gql(q)["collections"]["nodes"]}
print("missing handles:", [h for h, *_ in BLOCKS if h not in nodes])
pgs = {p["handle"] for h, _, _, pg in BLOCKS for p in gql(
    '{ pages(first: 5, query: %s) { nodes { handle } } }' % json.dumps("handle:%s" % pg.replace("/pages/", "")))["pages"]["nodes"]}
print("missing pages:", sorted({pg.replace("/pages/", "") for _, _, _, pg in BLOCKS} - pgs))
for h, t, _, _ in BLOCKS:
    n = nodes.get(h)
    if n:
        print("  %-38s products %5d  block=%s" % (h[:38], n["productsCount"]["count"],
                                                  "EXISTS" if n["blk"] else "none"))

todo = [(h, t, tbl, pg) for h, t, tbl, pg in BLOCKS if h in nodes and not nodes[h]["blk"]]
print("to write:", len(todo))
if MODE != "apply":
    print("(inspect only)")
    sys.exit(0)

mf = []
for h, t, tbl, pg in todo:
    mf.append({"ownerId": nodes[h]["id"], "namespace": "custom", "key": "answer_block",
               "type": "multi_line_text_field", "value": t})
    mf.append({"ownerId": nodes[h]["id"], "namespace": "custom", "key": "answer_note",
               "type": "multi_line_text_field", "value": note(tbl, pg)})
r = gql("""mutation($m: [MetafieldsSetInput!]!) {
             metafieldsSet(metafields: $m) { metafields { key } userErrors { field message } } }""", {"m": mf})
print("userErrors:", r["metafieldsSet"]["userErrors"], "written:", len(r["metafieldsSet"]["metafields"]))
