# -*- coding: utf-8 -*-
"""答案块第五十四批（batch 54）：2 数字 + 8 定性。用法: python scripts\write_answer_blocks_batch54.py [inspect|apply]"""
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
 ("drawers",
  "A chest of drawers wants 18 to 20 in of depth, 12 in of side clearance and 30 in of walkway, and a model taller "
  "than 40 in wants 24 in beside it so the top drawer is reached from the side.",
  "dresser-clearance.csv", "/pages/dresser-clearance"),

 ("home-improvement",
  "Most home improvement starts at the opening: a 32 in clear door and a 36 in hallway carry a 58 in sofa turned "
  "on its side, while an 84 in sofa needs the 36 in door and still only just passes. Measure before delivery day.",
  "doorway-stair-clearance.csv", "/pages/doorway-clearance"),

 ("bathroom-storage",
  "Bathroom storage is bought by the wall it must fit: a cabinet shallow enough to leave the door swing clear, "
  "drawers that pull out past the towel rail, and a finish that survives steam rather than swelling at the edge.",
  None, None),

 ("bath-mats",
  "A bath mat is bought by the floor it covers: a size that reaches from the tub edge to the first dry step, a "
  "backing that grips tile when wet, and a pile that dries between showers without holding the damp.",
  None, None),

 ("boho-floor-lamp",
  "A boho floor lamp is bought by the corner it fills: a shade that sits above eye level when you are seated, a "
  "base heavy enough for a rug edge, and a cord that reaches the socket without an extension.",
  None, None),

 ("ornaments-ball",
  "A ball ornament is bought by the tree it hangs on: a weight the branch holds without dipping, a cap that does "
  "not pull out when the box is tipped, and a finish that survives a season in the attic.",
  None, None),

 ("wind-chimes-and-bells-spinner",
  "A wind chime or spinner is bought by the exposure it hangs in: a tube length that sounds in a light breeze "
  "rather than a gale, a hanging point clear of the eaves, and a metal that does not spot in rain.",
  None, None),

 ("wearable-blankets-kids",
  "A kids wearable blanket is bought by the room temperature: a warmth rating for the season, an armhole and neck "
  "that stay clear when a child rolls, and a length short enough that a toddler is not walking on it at night.",
  None, None),

 ("wall-art-decals",
  "Wall decals are bought by the paint under them: a vinyl that lifts without taking the finish, a size that "
  "reads from the doorway rather than the nose, and a placement that leaves the switch plate and door frame clear.",
  None, None),

 ("holiday-table-runners-centerpieces",
  "A table runner and centrepiece are bought by the table they dress: a runner that stops short of each place "
  "setting, a centrepiece low enough to see over, and a base that does not slide when a sleeve catches it.",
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
