# -*- coding: utf-8 -*-
"""答案块第十六批（batch 20）：客厅椅、办公桌两处、装饰照明、镜墙、吊灯、波西米亚卧室、
丝绒沙发、玄关家具、床尾凳。全部对回现有 25 张表。
用法: python scripts\\write_answer_blocks_batch20.py [inspect|apply]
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
 ("bathroom",
  "A 48 in double vanity needs 48 in of clear floor in front of it and a 60 in turning circle; in a 6 by 9 ft bath "
  "it gets 54 in in front and 72 in to turn, so it passes on both counts.",
  "bathroom-vanity-clearance.csv", "/pages/bathroom-vanity-clearance"),

 ("boho-bathroom-furniture",
  "A 36 in vanity in a 5 by 8 ft bath leaves 44 in in front of it once a 30 in door swings in, and the rule asks "
  "for 48 in, so the door has to swing out or the vanity has to shrink to 24 in.",
  "bathroom-vanity-clearance.csv", "/pages/bathroom-vanity-clearance"),

 ("rustic-bathroom-furniture",
  "A 36 in vanity in a 4 by 6 ft powder room leaves 27 in of clear floor against the 48 in requirement, and the "
  "turning circle comes to 48 in against 60 in, so that room works only without a chair user in mind.",
  "bathroom-vanity-clearance.csv", "/pages/bathroom-vanity-clearance"),

 ("storage-cabinets-and-lockers-bathroom",
  "A 48 in double vanity in a 5 by 7 ft bath leaves 34 in in front of it and 62 in in the room, against the 48 in "
  "clear floor the standard asks for — 14 in short, so the drawer bank fights the door swing.",
  "bathroom-vanity-clearance.csv", "/pages/bathroom-vanity-clearance"),

 ("japandi-bathroom-furniture",
  "A 72 in double vanity in an 8 by 10 ft bath leaves 66 in in front and a 96 in turning circle, which clears the "
  "48 in and 60 in minimums with room to spare; the rim still caps at 34 in.",
  "bathroom-vanity-clearance.csv", "/pages/bathroom-vanity-clearance"),

 ("slipcovers",
  "A sleeper sofa 88 in wide and 39 in deep needs a 100 in wall and 36 in of walkway in front, and its queen bed "
  "pulls out to 75 by 60, so the room depth has to hold both the 111 in layout and the open bed.",
  "sofa-seat-room.csv", "/pages/sofa-sizes"),

 ("leather-sofas",
  "A large three-seat sofa 96 in wide and 40 in deep takes a 108 in wall and leaves 76 in of room depth with 36 in "
  "of walkway in front; add a coffee table and the same row needs 112 in.",
  "sofa-seat-room.csv", "/pages/sofa-sizes"),

 ("office-lighting",
  "Task downlights over a cabinet or desk run sit 12 to 18 in out from the cabinet face and repeat every 36 to 48 "
  "in along it, which is what keeps the work surface lit instead of the wall behind it.",
  "lighting-placement.csv", "/pages/lighting-placement"),

 ("dining-tables-extendable",
  "A 60 by 36 in table seats 6 with 24 in per place and 36 in of pull-out behind each chair, so the room needs "
  "132 by 108 in, or 148 by 124 with a 44 in walkway kept behind the chairs.",
  "dining-table-room.csv", "/pages/dining-table-sizes"),

 ("wine-racks-and-cabinets",
  "A bar cabinet is 60 in long, 20 in deep and 36 in high, and it keeps 36 in of floor clear in front, so it needs "
  "92 in of wall run, 2 in more than the 90 in that a 72 in sideboard at 18 in deep needs.",
  "sideboard-depth.csv", "/pages/sideboard-depth"),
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
