# -*- coding: utf-8 -*-
"""答案块第七十批（batch 70）：1 数字 + 9 定性。用法: python scripts\write_answer_blocks_batch70.py [inspect|apply]"""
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
 ("platform-beds",
  "A platform bed still needs walkway: allow 30 in along each side of a Queen and 36 in at the foot, measured from "
  "the mattress edge rather than the frame, plus 2 in for the rail. Measure before the frame arrives.",
  "mattress-sizes.csv", "/pages/mattress-sizes"),

 ("pendant-drops-and-finials",
  "A pendant drop or finial is bought by the height it hangs into: a stem that keeps the bulb above eye level over a "
  "table, a finial light enough not to sag the shade, and a canopy that hides the ceiling hole.",
  None, None),

 ("lounge-chairs",
  "A lounge chair is bought by the recline it gives without a lever: a back angle you can sit through a whole film "
  "in, a seat long enough to support the thigh, and arms that clear a laptop. Sit for ten minutes before you buy.",
  None, None),

 ("lids",
  "A lid is bought by the pot it has to seal: a rim that seats without rocking, a vent that lets steam out at the "
  "right rate, and a knob that stays cool enough to lift bare-handed. Try it on the pot you use most.",
  None, None),

 ("furniture-sets-wood",
  "A wood furniture set is bought by the finish across the pieces: one tone from sideboard to shelf, joints that "
  "will not open in a dry room, and tops that shrug off a wet glass. Ask what the drawers run on.",
  None, None),

 ("full-length-mirrors",
  "A full length mirror is bought by the floor and the light: standing room to back up far enough to see your shoes, "
  "a tilt that catches the window, and a frame that does not show fingerprints. Check it from four steps back.",
  None, None),

 ("dolls-and-plush",
  "Dolls and plush are bought by the hands they land in: stitching that survives a wash, eyes fixed rather than "
  "glued, and a size a child can carry without dragging it along the floor. Wash one before you trust it.",
  None, None),

 ("christmas-wreaths-garlands",
  "A wreath or garland is bought by the door it hangs on: a hook that clears the weather strip, greenery that holds "
  "its colour indoors, and lights with a battery box you can hide behind the door frame or the hinge side.",
  None, None),

 ("steamers",
  "A steamer is bought by the wardrobe it serves: a heat-up time you will actually wait for, a tank that fills "
  "without a funnel, and a cord long enough to reach the rail. Time the heat-up before you commit to it.",
  None, None),

 ("living-roomsets",
  "A living room set is bought as one room rather than three pieces: a sofa, chair and table that agree on seat "
  "height, a gap you can walk through, and a rug that holds them together. Tape the room out first.",
  None, None),
]

bad = []
for h, t, tb, pg in BLOCKS:
    n = len(t.split())
    digits = "".join(re.findall(r"\d", t))
    print("  %-40s %2d words  digits=%-18s %s" % (h[:40], n, digits or "-", tb or "QUAL"))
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
        print("  %-40s products %5d  block=%s" % (h[:40], n["productsCount"]["count"],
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
