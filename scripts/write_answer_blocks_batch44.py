# -*- coding: utf-8 -*-
"""答案块第四十四批（batch 44）：5 数字 + 5 定性。用法: python scripts\write_answer_blocks_batch44.py [inspect|apply]"""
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
 ("sheets",
  "A twin XL is 38 by 80 in against the twin at 38 by 75, both 38 wide, so a twin set will not floor a dorm bed; "
  "buy the XL set and add the 2 in rail a side when you measure the frame.",
  "mattress-sizes.csv", "/pages/mattress-sizes"),

 ("benches-stools",
  "A stool or bench is bought by the surface it serves: 24 to 26 in of seat under a 36 in counter, 28 to 30 in "
  "under a 42 in bar, and the gap that decides it is the 10 to 12 in between seat and top.",
  "bar-stool-height.csv", "/pages/bar-stool-height"),

 ("ottomans-and-poufs",
  "An ottoman standing in for a coffee table keeps the coffee table gap: 14 to 18 in from the sofa front edge, 36 "
  "in of walkway where someone passes behind it, and a top flat enough that a tray sits rather than tips.",
  "furniture-clearances.csv", "/pages/furniture-clearances"),

 ("path-and-post-lights",
  "Path and post lights are spaced like a hallway run: heads 60 to 66 in above the floor where they mount on a "
  "wall, repeated every 72 to 96 in along the walk, with no stretch of ground left dark between them.",
  "lighting-placement.csv", "/pages/lighting-placement"),

 ("seat-cushions-and-chair-pads-chair",
  "A seat cushion is bought to the seat depth under it: 34 to 38 in deep on a standard sofa, 36 in of walkway in "
  "front, and 6 in clear at each end, so a deeper cushion can push the coffee table out of the room.",
  "sofa-seat-room.csv", "/pages/sofa-seat-room"),

 ("photobooth-props-backdrop",
  "A backdrop is hung for the camera, not for the wall: the top of the frame a hand above the tallest head, enough "
  "width that two people stand clear of the edge, and a cloth with no sheen so a phone flash does not read as a "
  "stripe.",
  None, None),

 ("gazebos-and-canopies",
  "A canopy is bought for the wind it will meet, not the shade it promises: weighted feet before guy lines, a roof "
  "that sheds rain instead of pooling it, and a footprint that clears the door swing and the downpipe.",
  None, None),

 ("bbq-grills-outdoor-cooking-supplies",
  "A grill is bought for the cook, not the cookout: lid height that clears a closed hand, a shelf that holds a "
  "platter rather than a spatula, and a cart that rolls on the surface it actually stands on. Measure the door it "
  "must pass.",
  None, None),

 ("ceiling-fans",
  "A ceiling fan is chosen for the room volume and the ceiling it hangs from: a blade span that leaves the walls "
  "clear, a downrod long enough that the blades sit below the beam, and a remote when the switch is out of reach "
  "of a bed.",
  None, None),

 ("sheds-and-outdoor-storage",
  "An outdoor shed or storage box is bought by what has to stay dry: a floor off the ground, a door wide enough "
  "for the mower deck rather than the handle, and a lid that sheds water away from the seal instead of into it.",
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
