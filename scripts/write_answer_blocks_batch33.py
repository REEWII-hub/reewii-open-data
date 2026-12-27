# -*- coding: utf-8 -*-
"""答案块第三十三批（batch 33）：5 数字 + 5 定性。用法: python scripts\write_answer_blocks_batch33.py [inspect|apply]"""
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
 ("end-and-side-tables",
  "An end table is sized by the arm it serves: 6 in of clearance between the table edge and the sofa arm is enough "
  "to reach a cup, a 35 in deep loveseat takes a smaller top than a 40 in deep three-seater, and the 36 in front "
  "walkway gets counted before the table does.",
  "sofa-seat-room.csv", "/pages/sofa-sizes"),

 ("quilts-and-quilt-sets",
  "A quilt set is bought by the mattress under it: Queen is 60 by 80, and 2 in of frame rail each side puts the drop "
  "line at 64 by 83, so a set cut to the mattress alone leaves the rail bare. Buy the set after the frame, never "
  "before.",
  "mattress-sizes.csv", "/pages/mattress-sizes"),

 ("lighted-and-neon-signs-marquee",
  "A sign hangs like art, not like lighting: center it 57 in off the floor on a bare wall, or at 55 in above a sofa "
  "whose back sits at 32 with a 30 in tall piece and an 8 in gap. Higher than that and it reads as a shop window.",
  "wall-art-height.csv", "/pages/wall-art-hanging-height"),

 ("christmas-candleholders",
  "On a mantel the rule is stacked, not centered: the mantel top sits at 48 in, art above it starts 8 in higher, and "
  "the visual center lands near 71 in. Candleholders go on the shelf line, never in the gap the art is meant to "
  "breathe in.",
  "wall-art-height.csv", "/pages/wall-art-hanging-height"),

 ("seasonal-lighting",
  "Seasonal light is hung to a line, not to the roof: keep clips on the fascia, run the string 18 to 24 in off the "
  "wall so shadows fall behind it, and set wash fixtures 36 to 48 in apart. Nothing spans a doorway that has to "
  "close.",
  "lighting-placement.csv", "/pages/lighting-placement"),

 ("jar-candles-soy",
  "Soy wax is chosen for how it behaves cold: it pools wider, throws scent slower, and sets with a rough top after a "
  "burn. Trim the wick short, let the first burn reach the glass, and keep it out of a draught or the tunnel never "
  "levels.",
  None, None),

 ("home-d-cor-wind-chimes-and-bells",
  "A chime is tuned, not just hung: the striker should fall on the middle tube, the sail should catch moving air "
  "without spinning, and the longest tube belongs on the side away from the house. Bells want a sheltered eave or "
  "they ring in every storm.",
  None, None),

 ("diffusers",
  "A reed diffuser is a wick problem: more reeds mean more surface and a bottle that empties sooner, so start with "
  "fewer and flip them weekly. Keep it off a sunny sill and away from a return vent that steals the scent before the "
  "room gets it.",
  None, None),

 ("artificial-plants",
  "An artificial plant is read by its silhouette at the distance it is seen from: a stem that branches, leaves set "
  "at different angles, and a pot heavy enough to survive a door swing. Nothing on a high shelf needs fine detail.",
  None, None),

 ("pillowcases-and-protectors",
  "A pillowcase is bought by the pillow, not by the mattress: measure the insert corner to corner, expect the case "
  "to run slightly short after a hot wash, and pick a protector whose zip closes past the seam. Two spares beat one "
  "exact match.",
  None, None),
]

bad = []
for h, t, tb, pg in BLOCKS:
    n = len(t.split())
    digits = "".join(re.findall(r"\d", t))
    print("  %-40s %2d words  digits=%-14s %s" % (h[:40], n, digits or "-", tb or "QUAL"))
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
