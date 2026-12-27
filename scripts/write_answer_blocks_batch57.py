# -*- coding: utf-8 -*-
"""答案块第五十七批（batch 57）：2 数字 + 8 定性。用法: python scripts\write_answer_blocks_batch57.py [inspect|apply]"""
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
 ("bathroom-lighting",
  "Bathroom lighting is set by the mirror: sconces either side at 64 to 70 in above the floor and 28 to 36 in "
  "apart, or one fixture centred 75 to 80 in up, never a downlight behind your head. Hang the sconces before the mirror is fixed.",
  "lighting-placement.csv", "/pages/lighting-placement"),

 ("appliance-mixers-grinders",
  "A mixer or grinder wants a 36 in appliance zone on the counter and 24 in clear in front of it, so check the run "
  "against a 42 in aisle before you buy the bigger bowl, or the fridge door will foul it.",
  "kitchen-island-aisle.csv", "/pages/kitchen-island-aisle"),

 ("bells-sleigh-bells",
  "Sleigh bells are bought by the door they hang on: a cluster heavy enough to sound once rather than rattle, a "
  "strap that survives a season outdoors, and a tone that does not carry into the bedroom. Test the ring from the porch before hanging.",
  None, None),

 ("seasonal-tinsel",
  "Tinsel is bought by the tree it dresses: a strand that holds its shape rather than shedding, a colour that "
  "matches the lights you already own, and a pack count that covers the tree height you have. Measure the tree before ordering two packs.",
  None, None),

 ("holiday-ornament-storage",
  "Ornament storage is bought by the collection in January: dividers that hold each bauble apart, a box that stacks "
  "in the loft without crushing the bottom layer, and a lid that labels what is inside. Label the box by year, not by colour.",
  None, None),

 ("holiday-occ-thanksgiving",
  "Thanksgiving table pieces are bought by the table they sit on: a centrepiece low enough to talk over, serveware "
  "that passes without a second hand, and a runner that stops short of the gravy boat. Set the table once before the day itself.",
  None, None),

 ("lighting-bulbs-and-accessories",
  "Bulbs are bought by the fitting and the room: a colour temperature that matches the other lamps on the circuit, a "
  "base type read off the old bulb, and a dimmable rating if the switch is a dimmer. Buy two spares of each base.",
  None, None),

 ("figurine-ornaments",
  "A figurine ornament is bought by the branch it hangs from: a weight the tip will carry, a loop that sits behind "
  "the needles, and a glaze that does not chip when two baubles meet. Pack them with the loops still attached.",
  None, None),

 ("pillow-protectors",
  "A pillow protector is bought by the pillow inside it: a size that follows the pillow rather than the mattress, a "
  "zip that stays covered so it does not scratch, and a weave that washes hot without shrinking. Buy two so one is always clean.",
  None, None),

 ("file-cabinets-storage-cabinets",
  "A file cabinet is bought by what goes in it: drawers that pull out far enough to read a folder label, a lock that "
  "matters if the room is shared, and a depth that leaves the door swing clear. Measure the folder stack before ordering.",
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
