# -*- coding: utf-8 -*-
"""答案块第六十九批（batch 69）：2 数字 + 8 定性。用法: python scripts\write_answer_blocks_batch69.py [inspect|apply]"""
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
 ("display-shelving-etageres",
  "A hardcover shelf wants 9 in of interior depth for a 6.5 in book, 1 in of air behind it, and a 36 in aisle in "
  "front, which puts the narrowest comfortable room at about 45 in deep from shelf front to sofa back.",
  "bookshelf-depth.csv", "/pages/bookshelf-depth"),

 ("2-seater-sofas",
  "A two seater is roughly 58 by 35 in, so plan an 18 in gap to the coffee table and 36 in of walkway in front; a "
  "narrow room can go to 14 and 24 but the seat will feel tight.",
  "sofa-seat-room.csv", "/pages/sofa-seat-room"),

 ("games-and-tables",
  "Games and tables are bought by the room they need open: a playing surface that clears the chairs pushed back, a "
  "felt or top that survives a spill, and legs that do not catch a knee on the way up.",
  None, None),

 ("trash-cans",
  "A trash can is bought by the bag it takes and the foot it fits under: a pedal arc that does not hit the cabinet, "
  "a lid that seals against smell, and a liner size printed on the base so refills match.",
  None, None),

 ("security-and-flood-lights-flood",
  "A flood light is bought by the cone it throws: a beam aimed at the path rather than the neighbour, a housing that "
  "sheds water off the lens, and a switch you can reach without carrying a ladder through the wet grass.",
  None, None),

 ("greenhouses-and-raised-beds",
  "A raised bed is bought by the reach across it: a width you can tend from both sides without stepping in, a depth "
  "that suits the roots you grow, and drainage that does not pool after a night of rain.",
  None, None),

 ("bows-ribbons",
  "Bows and ribbons are bought by the edge they tie: a wire that holds a loop upright, a width that matches the box "
  "lid, and a colour that repeats in the wrap rather than arguing with it at the table.",
  None, None),

 ("wall-and-corner-shelves",
  "A wall or corner shelf is bought by the wall behind it: fixings that suit plaster or brick, a depth that clears "
  "the door swing, and a bracket rated for the load you actually plan to put on it, books and all.",
  None, None),

 ("tents",
  "A tent is bought by the pitch it needs: a footprint that fits the site, a door that opens under a tarp, and a "
  "peak height you can stand up in when the rain starts at two in the morning and the zip sticks.",
  None, None),

 ("smart-home-and-tech",
  "Smart home kit is bought by what happens when the wifi drops: a switch that still works by hand, a hub that runs "
  "local routines, and an app that does not retire the device after a couple of years, leaving a brick on the shelf.",
  None, None),
]

bad = []
for h, t, tb, pg in BLOCKS:
    n = len(t.split())
    digits = "".join(re.findall(r"\d", t))
    print("  %-42s %2d words  digits=%-18s %s" % (h[:42], n, digits or "-", tb or "QUAL"))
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
        print("  %-42s products %5d  block=%s" % (h[:42], n["productsCount"]["count"],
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
