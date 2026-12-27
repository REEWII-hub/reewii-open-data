# -*- coding: utf-8 -*-
"""答案块第六十六批（batch 66）：3 数字 + 7 定性。用法: python scripts\write_answer_blocks_batch66.py [inspect|apply]"""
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
 ("bedroom-furniture-sets-full",
  "A full bedroom set is planned at 126 by 111 in of furniture footprint, so the room wants at least 36 in of aisle "
  "on the open sides and 24 in is the tight number at the foot of the bed.",
  "bedroom-circulation.csv", "/pages/bedroom-circulation"),

 ("commercial-emergency-lighting",
  "Commercial emergency lighting follows the egress route: a 32 in clear door, a 36 in corridor and a 36 in stair, "
  "with fixtures placed so the path stays lit before the room goes dark. Test it on battery, not on mains.",
  "doorway-stair-clearance.csv", "/pages/doorway-clearance"),

 ("chairs-accent-seating",
  "An accent chair beside a sofa wants 6 in of end clearance and a 36 in walkway in front, so two chairs and a sofa "
  "need the room measured before the second chair is ordered and the rug is cut.",
  "sofa-seat-room.csv", "/pages/sofa-seat-room"),

 ("traditional-kitchen-furniture",
  "Traditional kitchen pieces are bought by the door and drawer fronts: a profile that wipes clean, a rail that "
  "clears a kettle, and a finish that takes steam without lifting at the edge. Check the drawer pull reach with a full hand.",
  None, None),

 ("mid-century-modern-kitchen-furniture",
  "Mid-century kitchen pieces are bought by the line they hold: a cabinet front flush with the counter edge, "
  "handles all at one height, and a wood tone that survives a steamy room without going grey, swollen or lifting at the seams.",
  None, None),

 ("doormats",
  "A doormat is bought by the door it sits under: a thickness that clears the swing, a backing that does not slide "
  "on tile, and a pile that shakes out rather than holds grit through a whole winter of boots.",
  None, None),

 ("cookware-and-small-appliances",
  "Cookware and small appliances are bought by the cupboard they return to: a diameter that nests, a handle that "
  "stays cool, and a cord that wraps without a fight in the drawer. Measure the shelf height before you buy it.",
  None, None),

 ("storage-cabinets-and-lockers-garage",
  "Garage lockers are bought by the tools they hold: a shelf that takes a case, a door that opens past the car, and "
  "a lock that matters if the side door is left open overnight in a shared apartment garage.",
  None, None),

 ("photo-frames",
  "A photo frame is bought by the print it holds: a mat wide enough to let it breathe, glass that does not glare "
  "under a lamp, and a hanger rated for the weight on old plaster walls that crumble around a nail.",
  None, None),

 ("specialty-cookware",
  "Specialty cookware is bought by the one job it does: a pan that heats evenly on your hob type, a lid that seals "
  "without a gasket to lose, and a handle that stays cool on the stove. Match the base to the hob.",
  None, None),
]

bad = []
for h, t, tb, pg in BLOCKS:
    n = len(t.split())
    digits = "".join(re.findall(r"\d", t))
    print("  %-46s %2d words  digits=%-20s %s" % (h[:46], n, digits or "-", tb or "QUAL"))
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
        print("  %-46s products %5d  block=%s" % (h[:46], n["productsCount"]["count"],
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
