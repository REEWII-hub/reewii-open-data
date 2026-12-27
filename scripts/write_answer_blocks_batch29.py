# -*- coding: utf-8 -*-
"""答案块第二十九批（batch 29）：6 数字 + 4 定性。用法: python scripts\write_answer_blocks_batch29.py [inspect|apply]"""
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
 ("storage-cabinets-and-lockers-entryway",
  "A locker run in a hallway eats the route, not the cabinet: keep 36 in of clear width past it, so a 14 in deep "
  "unit needs a 50 in corridor. Anything wider than a 32 in clear door opening arrives flat-packed or not at all, "
  "so measure the opening before the wall.",
  "doorway-stair-clearance.csv", "/pages/doorway-stair-clearance"),

 ("hallway-lighting",
  "Hallway light is placed by eye line and by spacing: sconces sit 60 to 66 in above the floor, roughly level with "
  "the top of the door trim, and repeat every 72 to 96 in along the run. Closer than 72 in and the wall starts to "
  "look striped.",
  "lighting-placement.csv", "/pages/lighting-placement"),

 ("laundry-baskets",
  "A basket needs the floor the machine door already claims: 36 in of front space is where the door swings and "
  "where the basket gets parked, 30 in is load-while-squatting, and the 6 in gap at the back belongs to hoses and "
  "the drain, not to storage.",
  "laundry-clearance.csv", "/pages/laundry-clearance"),

 ("bath-and-laundry-bathroom-storage",
  "Extra bathroom storage only works if the floor rule survives: 30 by 48 in of clear floor stays open in front of "
  "the vanity, 27 in of knee height stays open under a wall-hung unit, and the rim stays at or under 34 in. Storage "
  "that eats the clear floor gets taken back out.",
  "bathroom-vanity-clearance.csv", "/pages/bathroom-vanity-clearance"),

 ("rustic-coffee-table",
  "Distance, not width, is what makes a coffee table read as cramped: 14 to 18 in from the sofa front to the table "
  "edge is the working band, and a 24 in deep top fills a small room before the seating does. Measure the sofa, then "
  "the gap.",
  "coffee-table-room.csv", "/pages/coffee-table-sizes"),

 ("glam-entryway-tables",
  "A console is a wall object before it is furniture: let nothing project more than 4 in past its own front and keep "
  "36 in of clear walking width beyond that edge, or the entry becomes single file. The top is for the tray, not for "
  "the mail.",
  "furniture-clearances.csv", "/pages/furniture-clearance-dimensions"),

 ("fall-decor-under-20",
  "Cheap seasonal decor is replaced, not stored, so buy by surface: one tray for the table, one wreath for the door, "
  "one runner for the sideboard. Anything under a twenty that needs its own box costs more in storage than it did on "
  "the shelf.",
  None, None),

 ("electric-blankets",
  "An electric blanket is bought by cord length and by washability, not by warmth setting: check that the cord "
  "reaches the outlet without crossing the floor, and that the controller comes off before the blanket goes in the "
  "machine. A heated throw on a sofa needs a socket behind it, not beside it.",
  None, None),

 ("photo-albums",
  "An album is judged by the shelf it will live on: the same trim for every volume so the spines line up, a slipcase "
  "only where the shelf is enclosed, and no size that needs its own bookend. Print the year on the spine or the "
  "stack becomes undated.",
  None, None),

 ("christmas-stocking-holders",
  "A stocking holder is a weight problem before it is a decor problem: the stocking plus its contents pulls straight "
  "down, so the hook must clamp the mantel rather than hang from it, and heavy stockings go nearest the wall. Empty "
  "stockings can hang from anything.",
  None, None),
]

bad = []
for h, t, tb, pg in BLOCKS:
    n = len(t.split())
    digits = "".join(re.findall(r"\d", t))
    print("  %-38s %2d words  digits=%-12s %s" % (h[:38], n, digits or "-", tb or "QUAL"))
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
        print("  %-38s products %5d  block=%s" % (h[:38], n["productsCount"]["count"],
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
