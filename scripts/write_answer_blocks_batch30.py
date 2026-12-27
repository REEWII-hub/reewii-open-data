# -*- coding: utf-8 -*-
"""答案块第三十批（batch 30）：6 数字 + 4 定性。用法: python scripts\write_answer_blocks_batch30.py [inspect|apply]"""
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
 ("rustic-entryway-furniture",
  "An entry console is the shallowest case in the set: 36 in long, 14 in deep, 30 in high, with 36 in of service "
  "zone in front for the door and the bag drop, and 36 in of walkway past it. Past 16 in deep it stops being a "
  "console and starts being a dresser.",
  "sideboard-depth.csv", "/pages/sideboard-depth"),

 ("traditional-entryway-tables",
  "An entry table sits in the tightest traffic of the house: keep the 32 in clear door opening and the 36 in route "
  "free, then check it against the widest thing that ever passes. A three-seat sofa on its side needs 36 in of "
  "passable width, which a 30 in door cannot give.",
  "doorway-stair-clearance.csv", "/pages/doorway-stair-clearance"),

 ("traditional-entryway-furniture",
  "Entry furniture is judged by what it takes from the route: nothing projecting more than 4 in past its own front, "
  "36 in of clear width beyond that edge, and shelves no higher than 48 in so the keys land without a stool. The "
  "bench is the one piece allowed to be sat on.",
  "furniture-clearances.csv", "/pages/furniture-clearance-dimensions"),

 ("japandi-coffee-tables",
  "A low table only works with the gap behind it: keep 18 in from the sofa front to the table edge and 24 in of "
  "walkway on the far side, with a 24 in deep top in front of a 34 in deep sofa. Go wider than the sofa and the room "
  "reads as a showroom.",
  "coffee-table-room.csv", "/pages/coffee-table-sizes"),

 ("coffee-tables-mdf",
  "MDF changes the finish, not the geometry: in front of an 84 in three-seater the top runs 42 to 56 in long and 24 "
  "in deep at 16 in high, on the same 18 in gap. A sealed edge is what keeps a budget top from swelling at the first "
  "spill.",
  "coffee-table-room.csv", "/pages/coffee-table-sizes"),

 ("traditional-entryway-cabinet",
  "A closed entry cabinet is bought by depth class: 14 in for a console against a hallway wall, 16 in for a standard "
  "case, 20 in once it becomes a bar cabinet at 36 in high. Every one of them still needs 36 in of service zone and "
  "36 in of walkway.",
  "sideboard-depth.csv", "/pages/sideboard-depth"),

 ("wearable-blankets",
  "A wearable blanket is sized by the person and by the chair it lives in: it should cover the shoulders while "
  "seated without pooling on the floor, and it should survive the same wash cycle as the throw it replaces. Hood or "
  "no hood is the only real decision.",
  None, None),

 ("fall-throw-pillow-covers",
  "Covers are bought a size up from the insert and swapped, not stored: two covers per insert is the whole rotation, "
  "one warm tone and one dark, and the zip goes at the bottom so the corner does not sag. Buy the insert first, then "
  "the cover.",
  None, None),

 ("scandinavian",
  "Scandinavian is a light decision before it is a colour decision: pale wood, one dark anchor, and textile that "
  "reads as texture rather than pattern. Buy the largest piece first, keep two surfaces empty, and let the lamps do "
  "the shaping after dark.",
  None, None),

 ("gift-wrap-supplies",
  "Wrap supplies are stored as a kit, not as a drawer: one roll per width, tape on the same spool every year, and a "
  "flat box for ribbon so it does not kink. Buy for the largest gift you give, because a short roll cannot be joined "
  "without a seam.",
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
