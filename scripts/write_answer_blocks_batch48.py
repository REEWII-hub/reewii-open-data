# -*- coding: utf-8 -*-
"""答案块第四十八批（batch 48）：4 数字 + 6 定性。用法: python scripts\write_answer_blocks_batch48.py [inspect|apply]"""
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
 ("black-light-fixtures",
  "A black light fixture is hung where a sconce would go: 60 to 66 in to its centre above the floor in a room, or "
  "48 to 60 in beside a bed, so the glow lands on the wall rather than in anyone eyes.",
  "lighting-placement.csv", "/pages/lighting-placement"),

 ("standard-bed-frames-kids",
  "A kids bed frame is bought to the room around it: a twin is 38 by 75 in, and 36 in at the side plus 36 in at the "
  "foot open the need to 110 by 111 in before a toy chest goes in.",
  "bedroom-circulation.csv", "/pages/bedroom-circulation"),

 ("tabletop-lighting",
  "A table lamp is set by the eye it serves: shade bottom 48 to 60 in above the floor beside a bed, or 30 to 36 in "
  "above the surface it sits on, so the light falls on the page, not the wall.",
  "lighting-placement.csv", "/pages/lighting-placement"),

 ("trundle-beds",
  "A trundle bed is bought to the floor it rolls out over: 18 to 24 in of clear space at the foot, nothing "
  "breakable inside that band, because the second mattress arrives at shin height in the dark. Measure the open "
  "length before the bed is bought.",
  "furniture-clearances.csv", "/pages/furniture-clearances"),

 ("throw-pillows-and-covers",
  "Throw pillow covers are bought by the insert they wrap: a cover one size down makes a firm pillow, a hidden zip "
  "keeps the seam off a cheek, and two covers per insert gets a room through a season. Wash covers inside out.",
  None, None),

 ("throw-pillows",
  "Throw pillows are bought to the seat behind them: a low-back sofa wants a soft insert that collapses, a deep "
  "bench wants a firm one, and three across reads calmer than five with a gap in the middle. Squeeze the insert "
  "before committing.",
  None, None),

 ("floor-pillows",
  "A floor pillow is bought for the body that will sit on it: deep enough that hips do not bottom out on the floor, "
  "covered in something that can be vacced, and stored where the seat is rather than in a cupboard.",
  None, None),

 ("artificial-plants-flowers",
  "Faux flowers are chosen by the light where they will sit: silk petals fade on a south sill, coated stems read "
  "plastic under a warm bulb, and a mixed bunch beats one species repeated across a shelf. Dust them before the "
  "season turns.",
  None, None),

 ("artificial-plants-and-trees-greenery",
  "A faux tree is bought to the corner it fills: a canopy that reaches the height of the art beside it, a pot heavy "
  "enough that a cat cannot tip it, and leaves that can be dusted rather than wiped.",
  None, None),

 ("pet-friendly-sofas",
  "A pet-friendly sofa is chosen for the claws and the accidents: a tight weave that does not snag, cushions that "
  "unzip and wash, and a frame with legs high enough that a mop gets underneath. Test the fabric with a wet thumb.",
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
