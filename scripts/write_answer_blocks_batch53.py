# -*- coding: utf-8 -*-
"""答案块第五十三批（batch 53）：2 数字 + 8 定性。用法: python scripts\write_answer_blocks_batch53.py [inspect|apply]"""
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
 ("kids-comforter-sets",
  "A kids comforter set is cut for the mattress, not for the bed: a twin is 38 by 75 in, the frame runs 42 by 78 "
  "with a 2 in rail, and the drop should stop above the rail so it can still be tucked.",
  "mattress-sizes.csv", "/pages/mattress-sizes"),

 ("boho-dining-room-furniture",
  "A boho dining set is planned from the table out: 72 by 36 in seats six, opens the room to 144 by 108, and each "
  "seat needs 24 in of edge plus 44 in of walkway for a chair to pass.",
  "dining-table-room.csv", "/pages/dining-table-sizes"),

 ("lamp-shades",
  "A lamp shade is bought by the lamp it tops and the wall behind it: a width that clears the base by a margin, a "
  "lining that throws light down rather than out, and a fitting that needs no adapter.",
  None, None),

 ("vases",
  "A vase is bought by the stems it has to hold: a narrow neck that props a heavy head, a base wide enough not to "
  "tip when a cat brushes past, and a height that keeps the flower below eye level at the table.",
  None, None),

 ("liquid-motion-lamps",
  "A liquid motion lamp is bought for a desk rather than a nursery: a base heavy enough that a sleeve does not tip "
  "it, a bulb at the wattage the wax was made for, and a timer so it is not left running all night.",
  None, None),

 ("drying-racks",
  "A drying rack is bought by the load it takes: bars far enough apart that a jumper dries without a crease, a "
  "frame that folds flat behind a door, and a drip tray that empties without lifting the whole thing.",
  None, None),

 ("wall-decor",
  "Wall decor is bought by the wall it lands on: a group that holds one line rather than a scatter, hardware "
  "matched to the plaster rather than the frame, and a colour that survives the paint you will change first.",
  None, None),

 ("step-lights",
  "Step lights are bought by the stair they mark: a beam that washes the tread rather than the eye, a bezel that "
  "sits flush so a bare foot does not catch, and a warm tint that does not glare at night.",
  None, None),

 ("garden-pots-planters",
  "Garden pots are bought by the plant and the season: a diameter that leaves room for roots to move, a drainage "
  "hole that is not blocked by a saucer, and a material that survives a freeze rather than one that cracks in it.",
  None, None),

 ("decorative-lighting-projectors",
  "A decorative projector is bought for the surface it hits: a throw short enough for a small room, a mount that "
  "aims without a second trip up the ladder, and a timer so the neighbours are not lit all night.",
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
