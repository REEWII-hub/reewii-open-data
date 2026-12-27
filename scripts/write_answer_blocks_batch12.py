# -*- coding: utf-8 -*-
"""答案块第八批（batch 12）：家居装饰（两处挂画）、卫浴、餐椅净距两个、厨具、床品、灯饰配件。
数字全部对回 CSV。
用法: python scripts\\write_answer_blocks_batch12.py [inspect|apply]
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
 ("home-decor-shop",
  "Above an 84 in sofa with a 32 in back, art 30 in tall hangs with an 8 in gap, putting its centre at 55 in. "
  "It should run 56 to 63 in wide, two thirds to three quarters of the sofa, and the 57 in museum centre is "
  "the tie-breaker when that sits low.",
  "wall-art-height.csv", "/pages/wall-art-hanging-height"),

 ("home-decor",
  "Over a 64 in queen headboard that tops out at 50 in, a 24 in piece leaves a 6 in gap and lands its centre "
  "at 68 in, 11 in above the museum line. Keep that gap under 10 in, or the art floats away from the bed.",
  "wall-art-height.csv", "/pages/wall-art-hanging-height"),

 ("kitchen-bath",
  "A 48 in double vanity in a 6 by 9 ft bath leaves 86 in in front, 54 in clear once a 32 in door swing is "
  "taken out, against the 48 in required. The 72 in turning circle still fits, so the room works as an "
  "accessible bath.",
  "bathroom-vanity-clearance.csv", "/pages/bathroom-vanity-clearance"),

 ("dining-kitchen",
  "Sixty inches from the table edge to the wall is the first figure that both seats and passes: 30 in of chair "
  "pull-out plus 30 in clear behind. At 44 in the chair still clears the edge but the aisle behind it is only "
  "14 in.",
  "dining-chair-pullout.csv", "/pages/dining-chair-pullout"),

 ("kitchen-dining",
  "Pushing the table edge 66 in off the wall gives 30 in of pull-out and 36 in of walkway behind a seated "
  "diner, which is the first run that lets someone pass without asking. Below 60 in the pass has to become a "
  "squeeze.",
  "dining-chair-pullout.csv", "/pages/dining-chair-pullout"),

 ("cookware",
  "An open dishwasher or oven door stands about 24 in proud of the cabinet face, a fridge door about 36 in, so "
  "the aisle keeps 42 in with 24 in of that zone reserved, and 48 in where the fridge swings into it.",
  "kitchen-island-aisle.csv", "/pages/kitchen-island-aisle-width"),

 ("bedding-and-textiles-pillows-and-cushions",
  "A queen mattress is 60 by 80 in, and its frame rails take it to 64 by 83 in. Allow 30 in at the side and "
  "36 in at the foot, so the room has to be 124 by 119 in before any nightstand goes in.",
  "mattress-sizes.csv", "/pages/mattress-sizes"),

 ("lighting-accessories",
  "Task downlights over a cabinet run sit 12 to 18 in out from the cabinet face and 36 to 48 in apart along "
  "it, so the light lands on the worktop and the doors stay out of the beam, which is why a 12 in cabinet "
  "reads brighter than a 24 in one.",
  "lighting-placement.csv", "/pages/lighting-placement"),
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
