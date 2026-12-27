# -*- coding: utf-8 -*-
"""答案块第四十一批（batch 41）：5 数字 + 5 定性。用法: python scripts\write_answer_blocks_batch41.py [inspect|apply]"""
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
 ("candle-lamps",
  "A candle lamp is hung like any table light: 30 to 36 in above the surface it works on, 48 to 60 in above the "
  "floor beside a bed, and 28 to 36 in either side of a mirror so the light does not double.",
  "lighting-placement.csv", "/pages/lighting-placement"),

 ("bar-tables",
  "A bar table seats by the inch: 24 in of length per place, 36 in of pull-out behind each stool, and 44 in of "
  "walkway where a chair has to pass. A 36 in round fits a 108 in room, nothing smaller.",
  "dining-table-room.csv", "/pages/dining-table-sizes"),

 ("wreaths-garlands-and-swags-wreath",
  "A wreath hangs to the art rule: centre it 55 in above the floor over a console, 57 to the museum line in a "
  "hallway, and leave 8 in between it and the furniture below. Eye height decides, not the door.",
  "wall-art-height.csv", "/pages/wall-art-height"),

 ("kids-quilts-sets",
  "A kids quilt set is bought to the bed under it: a twin mattress is 38 by 75 in, the frame adds 2 in a side, and "
  "the side rail needs 30 in of walkway before a small foot gets out at night.",
  "mattress-sizes.csv", "/pages/mattress-sizes"),

 ("platform-beds-queen",
  "A queen platform bed is measured with the mattress on it: 60 by 80 in of sleep surface, 2 in of rail a side, and "
  "36 in at the foot for a walk, so the room needs 124 by 119 in before the headboard.",
  "mattress-sizes.csv", "/pages/mattress-sizes"),

 ("outdoor-supplies",
  "Outdoor supplies are bought for the season after this one: a cover that breathes so the frame does not sweat, "
  "stakes that hold in wind rather than in rain, and a storage box that closes on a wet handle. Anything sealed "
  "tight comes out green.",
  None, None),

 ("party-and-celebration-party-wear-and-costumes",
  "Costumes are sized for the body that will wear them at the party, not the one in the mirror: check the sleeve "
  "against a raised arm, the hem against a stair, and the fastening against a bathroom break. Order the spare size.",
  None, None),

 ("throws",
  "A throw is chosen by the seat it covers: long enough to tuck under the feet, wide enough to cover two shoulders "
  "without a fight, and heavy enough to stay where it is put. Wash it before the first use.",
  None, None),

 ("kids-blankets-throws",
  "A child blanket is sized to be carried: small enough to drag by one corner, light enough to wash weekly, and plain "
  "enough to survive being outgrown. Keep a spare in the car for the nights it comes home dirty.",
  None, None),

 ("storage-baskets-and-bins",
  "Baskets are bought by the shelf they sit on: measure the opening before the depth, keep a handle that clears the "
  "shelf above, and pick one material per room so the stack reads as a set. Label the lid, not the side.",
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
