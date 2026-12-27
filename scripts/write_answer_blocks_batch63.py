# -*- coding: utf-8 -*-
"""答案块第六十三批（batch 63）：1 数字 + 9 定性。用法: python scripts\write_answer_blocks_batch63.py [inspect|apply]"""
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
 ("dining-room-lighting",
  "A dining chandelier hangs 30 in above the tabletop rather than centred in the room, and climbs 3 in for each foot "
  "of ceiling above 8 ft, so the table sets the drop. Hang it before the sideboard is placed.",
  "lighting-placement.csv", "/pages/lighting-placement"),

 ("billiard-pool-table-lights",
  "Pool table lights are bought by the table they must cover: a bar long enough to light the rails evenly, brackets "
  "that clear a cue on the backswing, and a shade that does not glare into a player's eye. Check the height against the tallest player.",
  None, None),

 ("patio-seating",
  "Patio seating is bought by the surface it stands on: feet that do not sink into gravel, cushions that dry after "
  "rain, and a frame that survives a winter outdoors under a cover. Store the cushions indoors, not in the frame.",
  None, None),

 ("minimalist-dining-room-furniture",
  "Minimalist dining pieces are bought by subtraction: one material across table and chairs, a top thin enough to "
  "look light but stiff enough not to flex, and no detail that catches a tablecloth. Sit at the narrow end before you commit.",
  None, None),

 ("industrial-and-area-lights-bay",
  "Bay and area lights are bought by the ceiling they work under: a beam that spreads across the floor between "
  "trusses, a driver rated for dust, and a mount that reaches without a chain. Measure the truss spacing before ordering.",
  None, None),

 ("tableware-and-serveware",
  "Serveware is bought by the table it lands on: a platter that fits between the plates, handles that clear an oven "
  "glove, and a finish that survives the dishwasher without crazing. Set the whole table once before the day itself.",
  None, None),

 ("water-fountains",
  "A fountain is bought by the sound you want: a drop height that masks traffic without shouting, a pump you can "
  "reach for cleaning, and a basin that does not splash the wall behind it. Run it an hour before guests arrive.",
  None, None),

 ("cooking-torches",
  "A cooking torch is bought by the hand that fills it: a tank that holds enough for a whole tray of desserts, a "
  "flame that stays where it is aimed, and a safety lock that does not fight you. Fill it away from the flame.",
  None, None),

 ("strobe-lights",
  "A strobe light is bought by the room it will run in: a rate slow enough not to upset a guest, a beam that hits "
  "the wall rather than the eyes, and a switch you can find in the dark. Try the slowest rate in the room first.",
  None, None),

 ("outdoor-and-garden-umbrellas-and-shade",
  "Outdoor shade is bought by the sun path across the day: a cantilever that reaches the seating without a pole "
  "through the table, a fabric rated against fade, and a base one person can move. Close it before the wind picks up.",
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
