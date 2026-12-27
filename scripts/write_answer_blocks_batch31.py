# -*- coding: utf-8 -*-
"""答案块第三十一批（batch 31）：4 数字 + 6 定性。用法: python scripts\write_answer_blocks_batch31.py [inspect|apply]"""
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
 ("glam-buffets-sideboards",
  "A buffet is a depth decision before a style one: 60 in long, 16 in deep and 34 in high is the standard dining "
  "case, and it needs 36 in of service zone in front plus 36 in of walkway past it. Deeper than 18 in and the "
  "plates at the back stop being reachable.",
  "sideboard-depth.csv", "/pages/sideboard-depth"),

 ("sideboards-and-buffets",
  "Longer is not better: a 72 in case steps up to 18 in deep at the same 34 in height and still wants 36 in of "
  "service zone, so a 10 ft wall takes it and a 7 ft wall does not. Measure the wall, then the run of drawer fronts, "
  "then the walkway.",
  "sideboard-depth.csv", "/pages/sideboard-depth"),

 ("standard-bed-frames",
  "A standard frame is bought by mattress, not by headboard: Queen at 60 by 80 adds 2 in of rail each side for a 64 "
  "by 83 in footprint, and the room still needs 30 in of walkway beside it and 36 in at the foot. Twin frames start "
  "at 38 by 75.",
  "mattress-sizes.csv", "/pages/mattress-sizes"),

 ("outdoor-patio-furniture",
  "Patio seating follows the indoor numbers with less forgiveness: 36 in of front walkway to the rail or the "
  "planter, 6 in of end clearance for the arm, and a 38 in deep three-seat frame. Sand and a slope make a tight "
  "layout feel tighter than the plan says.",
  "sofa-seat-room.csv", "/pages/sofa-sizes"),

 ("outdoor",
  "Buying for outdoors starts with what weather will do to it, not with how it photographs: metal that drains, "
  "timber grown for wet, fabric that fades evenly. Anything with a cushion needs a dry place to spend the winter, or "
  "a cover that actually ties down.",
  None, None),

 ("garden-decor",
  "Garden decor is read at two distances: what shows from the window and what shows from the path. Put the tall "
  "pieces where they frame a view, keep the small ones near the door where they are seen, and leave one bed with "
  "nothing in it.",
  None, None),

 ("jar-candles",
  "A jar candle is chosen by how it burns, not by the scent name: the first light should reach the rim or the wax "
  "tunnels, the wick gets trimmed before every use, and nothing sits under a shelf where heat collects. Wide jars "
  "want more than one wick.",
  None, None),

 ("party-packs",
  "A party pack is priced by headcount, so count guests before choosing a theme: plates and cups per person, one "
  "spare of each per table, and cutlery that matches how the food is served. Leftover themed stock rarely gets used "
  "twice.",
  None, None),

 ("balloons",
  "Balloons are a volume problem before they are a colour problem: they need ceiling, a weight at the floor, and a "
  "door they can pass through inflated. Cluster them low enough to walk past, and keep the ribbon shorter than the "
  "drop or the arrangement becomes a curtain.",
  None, None),

 ("lanterns",
  "A lantern is placed by the light it throws, not by its size: group the small ones at a single height, keep the "
  "largest where a shadow is welcome, and never let a candle lantern share a shelf with paper. The glass gets hot on "
  "the sides, not only above.",
  None, None),
]

bad = []
for h, t, tb, pg in BLOCKS:
    n = len(t.split())
    digits = "".join(re.findall(r"\d", t))
    print("  %-38s %2d words  digits=%-14s %s" % (h[:38], n, digits or "-", tb or "QUAL"))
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
