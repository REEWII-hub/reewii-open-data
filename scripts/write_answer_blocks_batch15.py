# -*- coding: utf-8 -*-
"""答案块第十一批（batch 15）：装饰三处挂高、台灯、柜下灯、壁灯、路径灯、卫浴小件、沙发套、
家庭办公。数字全部对回 CSV。
用法: python scripts\\write_answer_blocks_batch15.py [inspect|apply]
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
 ("decor-1",
  "A grid of six 12 in pieces hangs on a 57 in centre line, which is the museum height and the one number that "
  "holds when there is no furniture below. Space the rows so every frame sits inside the same band, not on the "
  "furniture.",
  "wall-art-height.csv", "/pages/wall-art-hanging-height"),

 ("table-lamps",
  "Two numbers govern a table lamp: the shade top lands 30 to 36 in above the mattress top beside a bed, and "
  "the same lamp measured from the floor reads 48 to 60 in. Buy by the first figure and check the second.",
  "lighting-placement.csv", "/pages/lighting-placement"),

 ("lighted-neon-signs",
  "A sign over a mantel 48 in high hangs with an 8 in gap, so its centre lands at 71 in, 14 in above the "
  "museum line. The 57 to 60 in rule is written for empty walls; over a mantel the furniture sets the height.",
  "wall-art-height.csv", "/pages/wall-art-hanging-height"),

 ("clocks",
  "A wall clock in a hallway with no furniture under it hangs on a 57 in centre line, which is eye height for "
  "most adults and the figure galleries use. Rooms with a console below drop the clock to whatever the "
  "furniture rule gives.",
  "wall-art-height.csv", "/pages/wall-art-hanging-height"),

 ("under-cabinet-lights",
  "Task light over a counter sits 12 to 18 in out from the cabinet face, measured to the centre of the beam, "
  "and repeats every 36 to 48 in. Pull it further out and the light lands on the floor instead of the worktop.",
  "lighting-placement.csv", "/pages/lighting-placement"),

 ("wall-lights-and-sconces-sconce",
  "A wall sconce is centred 60 to 66 in above the finished floor, which clears a seated head and still washes "
  "the wall behind it. The band is figured from the floor, not the ceiling, so an 8 ft room and a 9 ft room "
  "take the same height.",
  "lighting-placement.csv", "/pages/lighting-placement"),

 ("night-lights",
  "Path lighting down a hallway repeats every 6 to 8 ft, at 60 to 66 in above the floor where it is a wall "
  "fixture. Closer spacing turns the corridor into a runway; wider and the floor goes into shadow between "
  "fixtures.",
  "lighting-placement.csv", "/pages/lighting-placement"),

 ("bath-accessories-cat2",
  "A 36 in vanity in a 4 by 6 ft powder room leaves 51 in in front, but a 24 in door swing cuts that to 27 in "
  "against the 48 in required, so the room is blocked by the door rather than by its size.",
  "bathroom-vanity-clearance.csv", "/pages/bathroom-vanity-clearance"),

 ("slipcovers-sofa",
  "A loveseat is 58 in wide and 35 in deep, so a cover has to fit 35 in over the back and arms rather than the "
  "38 in of a full sofa. The room behind it needs 70 by 71 in once 36 in of walkway is counted.",
  "sofa-seat-room.csv", "/pages/sofa-sizes"),

 ("home-office",
  "A 48 in home desk with two monitors is 24 in deep and 30 in high, and the chair behind it needs 42 in of "
  "pull-out plus 36 in of passage, which is why a 102 in deep room is the real minimum.",
  "desk-chair-clearance.csv", "/pages/desk-chair-clearance"),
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
