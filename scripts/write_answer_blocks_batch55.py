# -*- coding: utf-8 -*-
"""答案块第五十五批（batch 55）：1 数字 + 9 定性。用法: python scripts\write_answer_blocks_batch55.py [inspect|apply]"""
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
 ("storage-beds",
  "A storage bed raises the mattress 4 to 6 in above a standard frame, so plan the 36 in at the foot of a queen "
  "at 60 by 80 before the drawers, or the side drawers will not clear the rug.",
  "mattress-sizes.csv", "/pages/mattress-sizes"),

 ("christmas-village-tabletop",
  "A tabletop village is bought by the shelf it takes over: pieces at one scale rather than three, a footprint "
  "that leaves the sideboard usable in January, a cord route behind the backdrop rather than across the top, and a scale that matches the tree in the next room.",
  None, None),

 ("baking-mats",
  "A baking mat is bought by the tray it has to fit: a size cut for the sheet rather than one that curls at the "
  "edge, a silicone that takes oven heat without a smell, and a surface that washes clean of caramel and burnt sugar.",
  None, None),

 ("artificial-snow",
  "Artificial snow is bought by the surface it covers: a flake that holds on a branch instead of drifting to the "
  "floor, a finish that stays white rather than yellowing, and a pack size matched to the tree you own.",
  None, None),

 ("string-and-led-strip-lights-solar",
  "Solar string lights are bought by the hours of sun the spot gets: a panel that faces south rather than under a "
  "porch roof, a battery sized for a short winter day, and a warm colour that does not read blue at dusk.",
  None, None),

 ("specialty-clocks",
  "A specialty clock is bought by where it is read from: a face large enough at the far end of the room, a "
  "movement quiet enough for a bedroom wall, and a setting that survives a power cut without resetting.",
  None, None),

 ("pillow-inserts",
  "A pillow insert is bought one size up from its cover: enough fill that the corners stay pointed, a loft that "
  "holds rather than flattens by the second week, and a shell tight enough that feathers stay inside. Measure the cover flat before ordering.",
  None, None),

 ("game-recreation",
  "Game room pieces are bought by the space they are played in: a table with clearance for a cue or a controller "
  "swing, seating that pushes back without scraping, storage for the parts that get lost, and a floor that takes a chair wheel.",
  None, None),

 ("disco-ball-lamps",
  "A disco ball lamp is bought by the room it spins in: a motor quiet enough to sleep beside, a beam that lands on "
  "the ceiling rather than the screen, and a battery or cable route that suits the shelf.",
  None, None),

 ("figurines-and-statues",
  "A figurine is bought by the shelf it stands on: a base wide enough not to tip when a door slams, a scale that "
  "does not crowd its neighbours, and a finish that wipes clean rather than holds dust in the crevices.",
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
